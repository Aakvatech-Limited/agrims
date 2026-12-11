from pathlib import Path

from frappe.custom.doctype.property_setter.property_setter import make_property_setter

from agrims.patches.json_loader import get_json_records, get_valid_values

FOLDER = Path(__file__).parent / "property_setters_json"


def execute(folder: Path = FOLDER):
	"""Create or update the property setters in the JSON files."""
	for record in get_json_records(folder):
		values = get_valid_values("Property Setter", record)
		make_property_setter(
			doctype=values["doc_type"],
			fieldname=values.get("field_name"),
			property=values["property"],
			value=values["value"],
			property_type=values["property_type"],
			for_doctype=values.get("doctype_or_field") == "DocType",
		)
