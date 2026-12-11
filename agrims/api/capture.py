import frappe
from frappe import _
from frappe.model import table_fields
from frappe.utils import add_days, today

CAPTURE_DOCTYPES = {
	"Field Work Entry": "work_date",
	"Harvest Entry": "harvest_date",
	"Crew Attendance": "attendance_date",
}
PROTECTED_FIELDS = (
	"name",
	"docstatus",
	"workflow_state",
	"approved_by",
	"amended_from",
	"owner",
	"client_id",
)
EDITABLE_STATES = (None, "", "Draft", "Rejected")
MAX_CHANGES = 50
RECENT_DAYS = 7


@frappe.whitelist()
def get_masters() -> dict:
	"""Lists the capture page keeps on the device for offline use."""
	return {
		"blocks": frappe.get_list(
			"Block",
			filters={"status": ["!=", "Inactive"]},
			fields=["name", "crop", "status", "estate", "field"],
			limit=0,
		),
		"field_activities": get_field_activities(),
		"crops": get_crops(),
		"employees": frappe.get_list(
			"Employee", filters={"status": "Active"}, fields=["name", "employee_name"], limit=0
		),
		"crews": get_crews(),
		"recent": get_recent_records(),
	}


def get_field_activities() -> list:
	activities = frappe.get_list("Field Activity", filters={"disabled": 0}, fields=["name", "uom"], limit=0)
	rows = frappe.get_all(
		"Field Activity Crop",
		filters={"parent": ["in", [a.name for a in activities]], "parenttype": "Field Activity"},
		fields=["parent", "crop", "crop_stage"],
	)
	for activity in activities:
		activity.crops = [r for r in rows if r.parent == activity.name]
	return activities


def get_crops() -> list:
	crops = frappe.get_list(
		"Crop", filters={"disabled": 0}, fields=["name", "harvest_uom", "kg_per_harvest_uom"], limit=0
	)
	rows = frappe.get_all(
		"Crop Produce Type",
		filters={"parent": ["in", [c.name for c in crops]], "parenttype": "Crop"},
		fields=["parent", "produce_type"],
		order_by="idx",
	)
	for crop in crops:
		crop.produce_types = [r.produce_type for r in rows if r.parent == crop.name]
	return crops


def get_crews() -> list:
	crews = frappe.get_list("Crew", fields=["name", "estate"], limit=0)
	rows = frappe.get_all(
		"Crew Member",
		filters={"parent": ["in", [c.name for c in crews]], "parenttype": "Crew"},
		fields=["parent", "employee", "employee_name"],
		order_by="idx",
	)
	for crew in crews:
		crew.members = [r for r in rows if r.parent == crew.name]
	return crews


def get_recent_records() -> list:
	records = []
	for doctype, date_field in CAPTURE_DOCTYPES.items():
		fields = ["name", "client_id", "docstatus", f"{date_field} as date"]
		if frappe.get_meta(doctype).has_field("workflow_state"):
			fields.append("workflow_state")
		for row in frappe.get_list(
			doctype,
			filters={"owner": frappe.session.user, date_field: [">=", add_days(today(), -RECENT_DAYS)]},
			fields=fields,
			limit=200,
		):
			records.append({**row, "doctype": doctype})
	return records


@frappe.whitelist(methods=["POST"])
def sync(changes: list) -> list:
	"""Save offline changes as drafts; each change is applied on its own."""
	if len(changes) > MAX_CHANGES:
		frappe.throw(_("Send at most {0} changes at a time.").format(MAX_CHANGES))
	return [apply_change(frappe._dict(change)) for change in changes]


def apply_change(change) -> dict:
	if change.doctype not in CAPTURE_DOCTYPES or not change.client_id:
		return {"client_id": change.client_id, "status": "error", "message": _("Unknown change.")}
	existing = frappe.db.get_value(
		change.doctype, {"client_id": change.client_id}, ["name", "docstatus"], as_dict=True
	)
	if existing and not is_editable(change.doctype, existing):
		return {
			"client_id": change.client_id,
			"status": "conflict",
			"name": existing.name,
			"message": _("{0} is already submitted for approval or approved.").format(existing.name),
		}
	frappe.db.savepoint("capture_change")
	try:
		doc = frappe.get_doc(change.doctype, existing.name) if existing else frappe.new_doc(change.doctype)
		doc.update(get_allowed_values(change.doctype, change.doc or {}))
		doc.client_id = change.client_id
		doc.save()
	except (frappe.ValidationError, frappe.PermissionError) as error:
		frappe.db.rollback(save_point="capture_change")
		frappe.clear_messages()
		return {"client_id": change.client_id, "status": "error", "message": str(error)}
	return {"client_id": change.client_id, "status": "saved", "name": doc.name}


def get_allowed_values(doctype: str, values: dict) -> dict:
	"""Keep only the doctype's own fields; child rows keep only their own fields."""
	meta = frappe.get_meta(doctype)
	allowed = {}
	for key, value in values.items():
		field = meta.get_field(key)
		if not field or key in PROTECTED_FIELDS:
			continue
		if field.fieldtype in table_fields:
			value = [get_allowed_values(field.options, row) for row in value or []]
		allowed[key] = value
	return allowed


def is_editable(doctype: str, existing) -> bool:
	if existing.docstatus:
		return False
	if not frappe.get_meta(doctype).has_field("workflow_state"):
		return True
	return frappe.db.get_value(doctype, existing.name, "workflow_state") in EDITABLE_STATES
