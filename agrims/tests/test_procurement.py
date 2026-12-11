import frappe
from erpnext.accounts.doctype.budget.budget import BudgetError
from erpnext.accounts.utils import get_fiscal_year
from frappe.tests import IntegrationTestCase

from agrims.agrims.doctype.work_payment_period.test_work_payment_period import get_expense_account
from agrims.tests.utils import COMPANY, make_block


def make_stock_item(item_code: str, **values) -> str:
	if not frappe.db.exists("Item", item_code):
		item = {
			"doctype": "Item",
			"item_code": item_code,
			"item_group": "All Item Groups",
			"stock_uom": "Nos",
		}
		frappe.get_doc({**item, **values}).insert()
	return item_code


def get_warehouse() -> str:
	return frappe.db.get_value("Warehouse", {"company": COMPANY, "is_group": 0, "warehouse_name": "Stores"})


class TestProcurement(IntegrationTestCase):
	def test_purchase_documents_need_approval(self):
		roles = {
			name: frappe.get_all(
				"Workflow Transition", {"parent": name, "action": "Approve"}, pluck="allowed"
			)
			for name in ("Material Request Approval", "Purchase Order Approval")
		}
		self.assertEqual(set(roles["Material Request Approval"]), {"Crops Manager"})
		self.assertEqual(set(roles["Purchase Order Approval"]), {"Purchase Manager"})

	def test_estate_budget_stops_material_request(self):
		make_block()
		account = get_expense_account("Test Estate Inputs")
		fiscal_year = get_fiscal_year("2026-12-10", company=COMPANY)[0]
		frappe.get_doc(
			{
				"doctype": "Budget",
				"company": COMPANY,
				"budget_against": "Estate",
				"estate": "Test Estate",
				"from_fiscal_year": fiscal_year,
				"to_fiscal_year": fiscal_year,
				"account": account,
				"budget_amount": 1000,
				"distribution_frequency": "Yearly",
				"applicable_on_material_request": 1,
				"applicable_on_purchase_order": 1,
				"applicable_on_booking_actual_expenses": 1,
				"action_if_annual_budget_exceeded_on_mr": "Stop",
				"action_if_accumulated_monthly_budget_exceeded_on_mr": "Ignore",
			}
		).insert().submit()
		request = frappe.get_doc(
			{
				"doctype": "Material Request",
				"material_request_type": "Purchase",
				"company": COMPANY,
				"transaction_date": "2026-12-10",
				"schedule_date": "2026-12-20",
				"items": [
					{
						"item_code": make_stock_item("Test Foliar Feed"),
						"qty": 1,
						"rate": 5000,
						"warehouse": get_warehouse(),
						"expense_account": account,
						"estate": "Test Estate",
					}
				],
			}
		).insert()
		with self.assertRaises(BudgetError):
			request.submit()

	def test_agrochemical_needs_batch_and_expiry(self):
		frappe.db.set_single_value("Stock Settings", "enable_serial_and_batch_no_for_item", 1)
		with self.assertRaises(frappe.ValidationError):
			make_stock_item("Test Untracked Spray", is_agrochemical=1)
		make_stock_item(
			"Test Tracked Spray", is_agrochemical=1, has_batch_no=1, has_expiry_date=1, shelf_life_in_days=365
		)
