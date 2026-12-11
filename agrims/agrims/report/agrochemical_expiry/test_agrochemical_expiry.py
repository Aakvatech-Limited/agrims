import frappe
from frappe.tests import IntegrationTestCase
from frappe.utils import add_days, today

from agrims.agrims.report.agrochemical_expiry.agrochemical_expiry import execute
from agrims.tests.test_procurement import get_warehouse, make_stock_item
from agrims.tests.utils import COMPANY


def receive_batch(item: str, batch: str, expiry_date: str, qty: float):
	frappe.get_doc({"doctype": "Batch", "batch_id": batch, "item": item, "expiry_date": expiry_date}).insert()
	entry = frappe.get_doc(
		{
			"doctype": "Stock Entry",
			"stock_entry_type": "Material Receipt",
			"company": COMPANY,
			"items": [
				{
					"item_code": item,
					"t_warehouse": get_warehouse(),
					"qty": qty,
					"basic_rate": 100,
					"batch_no": batch,
					"use_serial_batch_fields": 1,
				}
			],
		}
	)
	entry.insert().submit()


class TestAgrochemicalExpiry(IntegrationTestCase):
	def test_lists_batches_in_stock_by_expiry(self):
		frappe.db.set_single_value("Stock Settings", "enable_serial_and_batch_no_for_item", 1)
		item = make_stock_item(
			"Test Fungicide", is_agrochemical=1, has_batch_no=1, has_expiry_date=1, shelf_life_in_days=365
		)
		receive_batch(item, "TF-SOON", add_days(today(), 10), 5)
		receive_batch(item, "TF-LATER", add_days(today(), 200), 8)

		rows = execute({"item": item})[1]
		self.assertEqual(
			[(r.batch, r.qty, r.days_to_expiry) for r in rows], [("TF-SOON", 5, 10), ("TF-LATER", 8, 200)]
		)
		self.assertEqual([r.batch for r in execute({"item": item, "within_days": 30})[1]], ["TF-SOON"])
