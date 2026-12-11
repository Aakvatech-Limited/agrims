import frappe
from frappe.model.workflow import apply_workflow
from frappe.tests import IntegrationTestCase

from agrims.agrims.doctype.harvest_entry.test_harvest_entry import make_harvest
from agrims.agrims.doctype.processing_entry.test_processing_entry import make_processing
from agrims.agrims.doctype.work_payment_period.test_work_payment_period import get_expense_account
from agrims.agrims.report.cost_per_kg.cost_per_kg import execute
from agrims.tests.utils import COMPANY, make_block, make_employee, make_staged_crop


def make_fiscal_year(year: str):
	if not frappe.db.exists("Fiscal Year", year):
		frappe.get_doc(
			{
				"doctype": "Fiscal Year",
				"year": year,
				"year_start_date": f"{year}-01-01",
				"year_end_date": f"{year}-12-31",
				"companies": [{"company": COMPANY}],
			}
		).insert()


def post_cost(amount: float, **dimensions):
	cash = frappe.db.get_value("Account", {"company": COMPANY, "account_type": "Cash", "is_group": 0})
	journal = frappe.get_doc(
		{
			"doctype": "Journal Entry",
			"company": COMPANY,
			"posting_date": "2028-01-15",
			"accounts": [
				{
					"account": get_expense_account("Test Field Costs"),
					"debit_in_account_currency": amount,
					**dimensions,
				},
				{"account": cash, "credit_in_account_currency": amount},
			],
		}
	)
	journal.insert().submit()


def make_cocoa_year():
	"""Cocoa block of 3 ha with 900 direct cost, 300 shared cost and 100 kg harvested in 2028."""
	make_fiscal_year("2028")
	make_staged_crop("Test Cocoa", ("Cherry", "Parchment", "Green"), start_month=7)
	make_block("TB-COCOA", crop="Test Cocoa", area_hectares=3, status="Mature")
	harvest = make_harvest(
		[{"employee": make_employee("Cocoa"), "quantity": 5}],
		block="TB-COCOA",
		harvest_date="2028-01-10",
		weighed_kg=100,
	).insert()
	apply_workflow(apply_workflow(harvest, "Submit for Approval"), "Approve")
	post_cost(900, crop="Test Cocoa", block="TB-COCOA", estate="Test Estate")
	post_cost(300)


class TestCostPerKg(IntegrationTestCase):
	def test_lot_and_grade_carry_the_harvest_cost(self):
		make_cocoa_year()
		frappe.db.set_single_value("Agrims Settings", "shared_cost_basis", "Harvested Kg")
		make_processing("L1", "Cherry", "Parchment", 30, 20, grade="A").submit()
		make_processing("L1", "Cherry", "Parchment", 30, 10, grade="B").submit()
		make_processing("L2", "Cherry", "Parchment", 40, 20, grade="A").submit()
		make_processing("L1", "Parchment", "Green", 30, 15, grade="A").submit()

		rows = execute({"company": COMPANY, "crop": "Test Cocoa", "crop_year": "2027-2028"})[1]
		summary = {
			(r["stage"], r["lot"], r["grade"]): (r["kg"], round(r["cost"]), r["cost_per_kg"]) for r in rows
		}
		self.assertEqual(
			summary,
			{
				("Cherry", None, None): (100, 1200, 12),
				("Parchment", "L1", "A"): (20, 480, 24),
				("Parchment", "L1", "B"): (10, 240, 24),
				("Parchment", "L2", "A"): (20, 480, 24),
				("Green", "L1", "A"): (15, 720, 48),
			},
		)
