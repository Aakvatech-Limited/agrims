from pathlib import Path

from frappe.custom.doctype.custom_field.custom_field import create_custom_fields

from agrims.patches.json_loader import get_json_records, get_valid_values

FOLDER = Path(__file__).parent / "custom_fields_json"


def execute(folder: Path = FOLDER):
	"""Create or update the custom fields in the JSON files."""
	fields_by_doctype = {}
	for record in get_json_records(folder):
		fields_by_doctype.setdefault(record["dt"], []).append(get_valid_values("Custom Field", record))
	create_custom_fields(fields_by_doctype, update=True)
