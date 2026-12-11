import frappe
from frappe.tests import IntegrationTestCase

from agrims.agrims.doctype.work_payment_period.test_work_payment_period import get_expense_account
from agrims.tests.test_procurement import get_warehouse, make_stock_item
from agrims.tests.utils import COMPANY, make_block

IGNORE_TEST_RECORD_DEPENDENCIES = [
	"Company",
	"Item",
	"Warehouse",
	"Vehicle",
	"UOM",
	"Stock Entry",
	"Asset",
	"Account",
]


def make_vehicle(plate: str = "T 100 AGR") -> str:
	if not frappe.db.exists("Vehicle", plate):
		frappe.get_doc(
			{
				"doctype": "Vehicle",
				"license_plate": plate,
				"make": "Tractor",
				"model": "Test",
				"last_odometer": 0,
				"fuel_type": "Diesel",
				"uom": "Litre",
			}
		).insert()
	return plate


def stock_fuel(qty: float) -> str:
	item = make_stock_item("Test Diesel", is_fuel=1, stock_uom="Litre")
	entry = frappe.get_doc(
		{
			"doctype": "Stock Entry",
			"stock_entry_type": "Material Receipt",
			"company": COMPANY,
			"items": [{"item_code": item, "t_warehouse": get_warehouse(), "qty": qty, "basic_rate": 3000}],
		}
	)
	entry.insert().submit()
	return item


def make_fuel_issue(qty: float, meter_reading: float, **values):
	issue = {
		"doctype": "Fuel Issue",
		"company": COMPANY,
		"posting_date": "2026-12-10",
		"vehicle": make_vehicle(),
		"item_code": "Test Diesel",
		"warehouse": get_warehouse(),
		"qty": qty,
		"meter_reading": meter_reading,
		"expense_account": get_expense_account("Test Fuel"),
	}
	return frappe.get_doc({**issue, **values}).insert()


class TestFuelIssue(IntegrationTestCase):
	def setUp(self):
		make_block()
		stock_fuel(500)

	def test_submit_issues_fuel_to_the_block(self):
		issue = make_fuel_issue(40, 1200, block="TB-01", posting_date="2026-12-11")
		issue.submit()
		row = frappe.get_doc("Stock Entry", issue.stock_entry).items[0]
		self.assertEqual(
			(row.qty, row.block, row.estate, row.s_warehouse), (40, "TB-01", "Test Estate", issue.warehouse)
		)

		issue.cancel()
		self.assertEqual(frappe.db.get_value("Stock Entry", issue.stock_entry, "docstatus"), 2)

	def test_needs_vehicle_or_machine_and_fuel_item(self):
		with self.assertRaises(frappe.ValidationError):
			make_fuel_issue(10, 0, vehicle=None)
		with self.assertRaises(frappe.ValidationError):
			make_fuel_issue(10, 0, item_code=make_stock_item("Test Not Fuel"))
