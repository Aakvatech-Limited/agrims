import json
import tempfile
from pathlib import Path

import frappe
from frappe.tests import IntegrationTestCase

from agrims.patches import create_custom_fields, create_property_setters

CUSTOM_FIELD = {
	"name": "UOM-agrims_test_field",
	"owner": "Administrator",
	"dt": "UOM",
	"fieldname": "agrims_test_field",
	"label": "Agrims Test Field",
	"fieldtype": "Data",
	"insert_after": "uom_name",
	"doctype": "Custom Field",
}

PROPERTY_SETTER = {
	"name": "UOM-uom_name-bold",
	"doctype_or_field": "DocField",
	"doc_type": "UOM",
	"field_name": "uom_name",
	"property": "bold",
	"property_type": "Check",
	"value": "1",
	"doctype": "Property Setter",
}


def write_json(folder: Path, records: list[dict]):
	(folder / "01_test.json").write_text(json.dumps(records))


class TestJsonCustomizations(IntegrationTestCase):
	def setUp(self):
		self.folder = Path(tempfile.mkdtemp())

	def test_custom_field_is_created_then_updated(self):
		write_json(self.folder, [CUSTOM_FIELD])
		create_custom_fields.execute(self.folder)
		self.assertEqual(
			frappe.db.get_value("Custom Field", "UOM-agrims_test_field", "label"), "Agrims Test Field"
		)

		write_json(self.folder, [{**CUSTOM_FIELD, "label": "Renamed"}])
		create_custom_fields.execute(self.folder)
		self.assertEqual(frappe.db.get_value("Custom Field", "UOM-agrims_test_field", "label"), "Renamed")

	def test_property_setter_is_applied_once(self):
		write_json(self.folder, [PROPERTY_SETTER])
		create_property_setters.execute(self.folder)
		create_property_setters.execute(self.folder)

		filters = {"doc_type": "UOM", "field_name": "uom_name", "property": "bold"}
		self.assertEqual(frappe.db.count("Property Setter", filters), 1)
		self.assertEqual(frappe.get_meta("UOM").get_field("uom_name").bold, 1)

	def test_shipped_json_files_apply(self):
		create_custom_fields.execute()
		create_property_setters.execute()
