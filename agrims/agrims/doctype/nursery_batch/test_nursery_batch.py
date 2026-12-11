import frappe
from frappe.tests import IntegrationTestCase
from frappe.utils import add_days, today

from agrims.agrims.doctype.work_payment_period.test_work_payment_period import get_expense_account
from agrims.agrims.report.nursery_cost_per_seedling.nursery_cost_per_seedling import execute
from agrims.tests.test_procurement import get_warehouse, make_stock_item
from agrims.tests.utils import COMPANY, make_block, make_crop

IGNORE_TEST_RECORD_DEPENDENCIES = ["Company", "Item", "Warehouse", "UOM", "Stock Entry", "Batch", "Account"]
STAGES = ("Test Sowing", "Test Raising", "Test Hardening")


def make_nursery_crop() -> str:
	crop = frappe.get_doc("Crop", make_crop())
	for stage in STAGES:
		if not frappe.db.exists("Nursery Stage", stage):
			frappe.get_doc({"doctype": "Nursery Stage", "stage_name": stage}).insert()
	crop.set("nursery_stages", [{"nursery_stage": stage} for stage in STAGES])
	crop.save()
	return crop.name


def make_nursery_batch(stages: list, **values):
	frappe.db.set_single_value("Stock Settings", "enable_serial_and_batch_no_for_item", 1)
	batch = {
		"doctype": "Nursery Batch",
		"company": COMPANY,
		"crop": make_nursery_crop(),
		"start_date": add_days(today(), -60),
		"seeds_sown": 100,
		"seedling_item": make_stock_item("Test Coffee Seedling", has_batch_no=1),
		"nursery_warehouse": get_warehouse(),
		"cost_account": get_expense_account("Test Nursery Costs"),
		"planting_account": get_expense_account("Test Planting Costs"),
		"stages": [
			{"nursery_stage": stage, "stage_date": add_days(today(), -50 + index), "alive_count": alive}
			for index, (stage, alive) in enumerate(stages)
		],
	}
	return frappe.get_doc({**batch, **values}).insert()


def book_nursery_cost(batch: str, amount: float):
	cash = frappe.db.get_value("Account", {"company": COMPANY, "account_type": "Cash", "is_group": 0})
	frappe.get_doc(
		{
			"doctype": "Journal Entry",
			"company": COMPANY,
			"posting_date": add_days(today(), -10),
			"accounts": [
				{
					"account": get_expense_account("Test Nursery Costs"),
					"debit_in_account_currency": amount,
					"nursery_batch": batch,
				},
				{"account": cash, "credit_in_account_currency": amount},
			],
		}
	).insert().submit()


class TestNurseryBatch(IntegrationTestCase):
	def test_stages_follow_crop_order_and_alive_falls(self):
		batch = make_nursery_batch([("Test Sowing", 95), ("Test Raising", 90)])
		self.assertEqual((batch.current_stage, batch.seedlings_alive), ("Test Raising", 90))
		with self.assertRaises(frappe.ValidationError):
			make_nursery_batch([("Test Raising", 90), ("Test Sowing", 85)])
		with self.assertRaises(frappe.ValidationError):
			make_nursery_batch([("Test Sowing", 90), ("Test Raising", 95)])

	def test_raise_and_issue_seedlings_at_nursery_cost(self):
		batch = make_nursery_batch([("Test Sowing", 95), ("Test Raising", 90)])
		with self.assertRaises(frappe.ValidationError):
			batch.raise_seedlings()

		batch.append(
			"stages",
			{"nursery_stage": "Test Hardening", "stage_date": add_days(today(), -5), "alive_count": 80},
		)
		batch.save()
		book_nursery_cost(batch.name, 1000)
		batch.raise_seedlings()
		self.assertEqual((batch.status, batch.nursery_cost, batch.cost_per_seedling), ("Raised", 1000, 12.5))
		self.assertEqual(frappe.db.get_value("Batch", batch.batch_no, "batch_qty"), 80)

		batch.stages[-1].alive_count = 70
		with self.assertRaises(frappe.ValidationError):
			batch.save()
		batch.reload()

		make_block()
		issue = frappe.get_doc("Stock Entry", batch.issue_seedlings("TB-01", 30, "Gap Filling"))
		self.assertEqual(
			(issue.items[0].block, issue.items[0].estate, issue.items[0].valuation_rate),
			("TB-01", "Test Estate", 12.5),
		)

		[row] = [r for r in execute({"company": COMPANY})[1] if r.name == batch.name]
		self.assertEqual((row.survival_percent, row.issued), (80, 30))
