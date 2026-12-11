import frappe
from frappe.tests import IntegrationTestCase

from agrims.tests.utils import make_block

IGNORE_TEST_RECORD_DEPENDENCIES = [
	"Company",
	"Employee",
	"Item",
	"UOM",
	"Material Request",
	"User",
	"Warehouse",
]
WAREHOUSE = "Stores - ATE"


def make_input_item(item_code: str = "Test Fungicide") -> str:
	if not frappe.db.exists("Item", item_code):
		frappe.get_doc(
			{"doctype": "Item", "item_code": item_code, "item_group": "All Item Groups", "stock_uom": "Nos"}
		).insert()
	return item_code


def make_request(**values):
	request = {
		"doctype": "Input Application Request",
		"field": "TF-01",
		"area": 2.5,
		"source_warehouse": WAREHOUSE,
		"justification": "Leaf rust above threshold",
		"items": [{"item_code": make_input_item(), "application_rate": 4}],
	}
	return frappe.get_doc({**request, **values})


class TestInputApplicationRequest(IntegrationTestCase):
	def setUp(self):
		make_block()

	def test_quantity_is_rate_times_area(self):
		request = make_request().insert()
		self.assertEqual(request.items[0].quantity, 10)
		self.assertEqual(request.estate, "Test Estate")

	def test_submit_creates_material_issue_and_cancel_removes_it(self):
		request = make_request().insert()
		request.submit()
		material_request = frappe.get_doc("Material Request", request.material_request)
		self.assertEqual(material_request.material_request_type, "Material Issue")
		self.assertEqual((material_request.items[0].qty, material_request.items[0].field), (10, "TF-01"))
		request.cancel()
		self.assertFalse(frappe.db.exists("Material Request", material_request.name))

	def test_block_of_another_field_is_rejected(self):
		if not frappe.db.exists("Field", "TF-02"):
			frappe.get_doc({"doctype": "Field", "field_code": "TF-02", "estate": "Test Estate"}).insert()
		with self.assertRaises(frappe.ValidationError):
			make_request(field="TF-02", block="TB-01").insert()
