import json
from pathlib import Path

import frappe

DEFAULT_FIELDS = {
	"name",
	"owner",
	"creation",
	"modified",
	"modified_by",
	"docstatus",
	"idx",
	"is_system_generated",
	"__last_sync_on",
	"doctype",
}


def get_json_records(folder: Path) -> list[dict]:
	"""Return records from every JSON file in the folder, in file name order."""
	records = []
	for path in sorted(folder.glob("*.json")):
		records.extend(json.loads(path.read_text()))
	return records


def get_valid_values(doctype: str, record: dict) -> dict:
	"""Keep only the record keys that are real columns of the doctype."""
	columns = set(frappe.get_meta(doctype).get_valid_columns()) - DEFAULT_FIELDS
	return {key: value for key, value in record.items() if key in columns}
