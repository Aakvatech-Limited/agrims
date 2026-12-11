import frappe
from frappe.model.workflow import apply_workflow
from frappe.tests import IntegrationTestCase

from agrims.agrims.doctype.field_work_entry.test_field_work_entry import make_entry
from agrims.agrims.doctype.harvest_entry.test_harvest_entry import make_harvest
from agrims.tests.utils import COMPANY, make_block, make_crop, make_employee

IGNORE_TEST_RECORD_DEPENDENCIES = [
	"Company",
	"Employee",
	"Salary Component",
	"Salary Structure",
	"Salary Structure Assignment",
	"Additional Salary",
	"Journal Entry",
	"UOM",
	"User",
]


def approve(doc):
	return apply_workflow(apply_workflow(doc.insert(), "Submit for Approval"), "Approve")


def make_rate(rate: float, **values):
	frappe.get_doc(
		{
			"doctype": "Work Rate",
			"company": COMPANY,
			"crop": "Test Coffee",
			"rate": rate,
			"effective_from": "2026-11-01",
			**values,
		}
	).insert().submit()


def assign_salary_structure(employee: str):
	if not frappe.db.exists("Salary Structure", "Test Casual Pay"):
		structure = frappe.get_doc(
			{
				"doctype": "Salary Structure",
				"name": "Test Casual Pay",
				"company": COMPANY,
				"payroll_frequency": "Monthly",
				"currency": frappe.get_cached_value("Company", COMPANY, "default_currency"),
			}
		)
		structure.insert()
		structure.submit()
	frappe.get_doc(
		{
			"doctype": "Salary Structure Assignment",
			"employee": employee,
			"salary_structure": "Test Casual Pay",
			"company": COMPANY,
			"from_date": "2026-01-01",
			"base": 0,
		}
	).insert().submit()


def get_expense_account(account_name: str) -> str:
	existing = frappe.db.get_value("Account", {"account_name": account_name, "company": COMPANY})
	if existing:
		return existing
	parent = frappe.db.get_value("Account", {"company": COMPANY, "root_type": "Expense", "is_group": 1})
	return (
		frappe.get_doc(
			{
				"doctype": "Account",
				"account_name": account_name,
				"company": COMPANY,
				"parent_account": parent,
				"account_type": "Expense Account",
			}
		)
		.insert()
		.name
	)


def set_wage_account():
	component = frappe.get_doc("Salary Component", "Piece Rate Pay")
	if not any(row.company == COMPANY for row in component.accounts):
		component.append(
			"accounts", {"company": COMPANY, "account": get_expense_account("Test Casual Wages")}
		)
		component.save()


def make_period(**values):
	period = {
		"doctype": "Work Payment Period",
		"company": COMPANY,
		"estate": "Test Estate",
		"from_date": "2026-12-01",
		"to_date": "2026-12-15",
		"payroll_date": "2026-12-31",
	}
	return frappe.get_doc({**period, **values}).insert()


class TestWorkPaymentPeriod(IntegrationTestCase):
	def setUp(self):
		make_block()
		set_wage_account()

	def test_collects_harvest_and_work_and_creates_additional_salary(self):
		picker = make_employee("Payroll")
		make_rate(500, rate_for="Harvest UOM", harvest_uom="Debe")
		activity = frappe.get_doc(
			{
				"doctype": "Field Activity",
				"activity_name": "Test Paid Weeding",
				"uom": "Debe",
				"rate_type": "Daily",
			}
		).insert()
		make_rate(3000, rate_for="Field Activity", field_activity=activity.name)
		approve(make_harvest([{"employee": picker, "quantity": 4}]))
		approve(make_harvest([{"employee": picker, "quantity": 99}], harvest_type="House"))
		approve(make_entry(activity.name, workers=[{"employee": picker}]))

		period = make_period()
		period.get_employees()
		row = next(r for r in period.employees if r.employee == picker)
		self.assertEqual((row.harvest_amount, row.work_amount, row.total_amount), (2000, 3000, 5000))

		with self.assertRaises(frappe.ValidationError):
			period.submit()
		assign_salary_structure(picker)
		period.reload()
		row = next(r for r in period.employees if r.employee == picker)
		row.adjustment = -500
		period.save()
		period.submit()
		row = next(r for r in period.employees if r.employee == picker)
		salary = frappe.get_doc("Additional Salary", row.additional_salary)
		self.assertEqual(
			(salary.amount, salary.docstatus, salary.salary_component), (4500, 1, "Piece Rate Pay")
		)

		period.cancel()
		self.assertEqual(frappe.db.get_value("Additional Salary", salary.name, "docstatus"), 2)

	def test_negative_balance_is_carried_forward(self):
		worker = make_employee("Advance")
		period = make_period(
			from_date="2026-10-01", to_date="2026-10-15", employees=[{"employee": worker, "adjustment": -800}]
		)
		period.submit()
		self.assertFalse(period.employees[0].additional_salary)

		next_period = make_period(from_date="2026-10-16", to_date="2026-10-31")
		next_period.get_employees()
		row = next(r for r in next_period.employees if r.employee == worker)
		self.assertEqual(row.carried_forward, -800)

	def test_missing_work_rate_is_reported(self):
		picker = make_employee("NoRate")
		make_block("TB-NORATE", crop=make_crop("Test Rice"))
		approve(
			make_harvest([{"employee": picker, "quantity": 1}], block="TB-NORATE", harvest_date="2026-08-10")
		)
		period = make_period(from_date="2026-08-01", to_date="2026-08-31")
		with self.assertRaises(frappe.ValidationError):
			period.get_employees()

	def test_overlapping_period_is_rejected(self):
		make_period(from_date="2026-09-01", to_date="2026-09-15").submit()
		with self.assertRaises(frappe.ValidationError):
			make_period(from_date="2026-09-10", to_date="2026-09-20")

	def test_labour_cost_is_posted_to_block_activity_and_crop(self):
		picker = make_employee("Allocation")
		assign_salary_structure(picker)
		make_rate(400, rate_for="Harvest UOM", harvest_uom="Debe", effective_from="2026-07-01")
		approve(make_harvest([{"employee": picker, "quantity": 5}], harvest_date="2026-07-10"))
		settings = frappe.get_single("Agrims Settings")
		settings.set("employer_contributions", [])
		settings.append(
			"employer_contributions",
			{"company": COMPANY, "account": get_expense_account("Test Employer NSSF"), "rate": 10},
		)
		settings.save()

		period = make_period(from_date="2026-07-01", to_date="2026-07-31")
		period.get_employees()
		[allocation] = period.allocations
		self.assertEqual(
			(allocation.block, allocation.crop, allocation.amount), ("TB-01", "Test Coffee", 2000)
		)
		period.submit()

		lines = frappe.get_all(
			"Journal Entry Account",
			filters={"parent": period.journal_entry},
			fields=["account", "block", "estate", "crop", "debit", "credit"],
		)
		debits = {
			(line.account.startswith("Test Employer"), line.block, line.crop): line.debit
			for line in lines
			if line.debit
		}
		self.assertEqual(debits, {(False, "TB-01", "Test Coffee"): 2000, (True, "TB-01", "Test Coffee"): 200})
		self.assertEqual(sum(line.credit for line in lines), 2200)

		period.cancel()
		self.assertEqual(frappe.db.get_value("Journal Entry", period.journal_entry, "docstatus"), 2)
