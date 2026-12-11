import frappe
from frappe.tests import IntegrationTestCase

from agrims.agrims.doctype.field_work_plan.test_field_work_plan import make_activity
from agrims.agrims.report.cost_per_kg.cost_per_kg import CropYearCost
from agrims.agrims.report.cost_per_kg.test_cost_per_kg import make_cocoa_year, post_cost
from agrims.costing import get_expenses
from agrims.tests.utils import COMPANY, make_block

IGNORE_TEST_RECORD_DEPENDENCIES = [
	"Company",
	"Employee",
	"Cost Center",
	"Account",
	"Journal Entry",
	"UOM",
	"User",
]


def get_asset_account() -> str:
	existing = frappe.db.get_value("Account", {"account_name": "Test Immature Blocks", "company": COMPANY})
	if existing:
		return existing
	parent = frappe.db.get_value("Account", {"company": COMPANY, "root_type": "Asset", "is_group": 1})
	return (
		frappe.get_doc(
			{
				"doctype": "Account",
				"account_name": "Test Immature Blocks",
				"company": COMPANY,
				"parent_account": parent,
				"account_type": "Capital Work in Progress",
			}
		)
		.insert()
		.name
	)


def set_treatment(treatment: str):
	settings = frappe.get_single("Agrims Settings")
	settings.set(
		"immature_cost_settings",
		[{"company": COMPANY, "treatment": treatment, "asset_account": get_asset_account()}],
	)
	settings.save()


def make_capitalisation() -> frappe._dict:
	return frappe.get_doc(
		{
			"doctype": "Immature Cost Capitalisation",
			"company": COMPANY,
			"posting_date": "2028-01-31",
			"from_date": "2028-01-01",
			"to_date": "2028-01-31",
		}
	).insert()


class TestImmatureCostCapitalisation(IntegrationTestCase):
	def setUp(self):
		make_cocoa_year()
		make_block("TB-YOUNG", crop="Test Cocoa", status="Immature", area_hectares=1)
		post_cost(
			400,
			crop="Test Cocoa",
			block="TB-YOUNG",
			estate="Test Estate",
			field_activity=make_activity("Holing"),
		)

	def test_immature_cost_is_left_out_of_cost_per_kg(self):
		filters = frappe._dict(company=COMPANY, crop="Test Cocoa", crop_year="2027-2028")
		immature_cost = CropYearCost(filters).total_cost
		frappe.db.set_value("Block", "TB-YOUNG", "status", "Mature")
		young_cost = get_expenses(COMPANY, "2027-07-01", "2028-06-30", crop="Test Cocoa", block="TB-YOUNG")
		self.assertAlmostEqual(CropYearCost(filters).total_cost - immature_cost, young_cost[0].cost)

	def test_capitalise_moves_immature_cost_to_asset(self):
		set_treatment("Capitalise")
		document = make_capitalisation()
		self.assertEqual([line.block for line in document.lines], ["TB-YOUNG"])
		document.submit()
		debit = frappe.db.get_value(
			"GL Entry",
			{"voucher_no": document.journal_entry, "account": get_asset_account(), "is_cancelled": 0},
			["debit", "block", "field_activity"],
			as_dict=True,
		)
		self.assertEqual(
			(debit.debit, debit.block, debit.field_activity), (document.total_amount, "TB-YOUNG", "Holing")
		)
		document.cancel()
		self.assertEqual(frappe.db.get_value("Journal Entry", document.journal_entry, "docstatus"), 2)

	def test_expense_treatment_cannot_capitalise(self):
		set_treatment("Expense")
		with self.assertRaises(frappe.ValidationError):
			make_capitalisation().submit()
