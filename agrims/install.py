import frappe
from erpnext.accounts.doctype.accounting_dimension.accounting_dimension import (
	get_doctypes_with_dimensions,
	make_dimension_in_accounting_doctypes,
)

from agrims.patches import create_custom_fields, create_property_setters

ROLES = ("Crops Senior Manager", "Crops Manager", "Crops User")
HARVEST_UOMS = ("Debe",)
EMPLOYMENT_TYPES = ("Permanent", "Casual", "Piece-rate")
ACCOUNTING_DIMENSIONS = ("Estate", "Field", "Block", "Field Activity", "Crop", "Nursery Batch")
INVENTORY_DIMENSIONS = ("Estate", "Field")
SALARY_COMPONENTS = {"Piece Rate Pay": "PRP"}
APPROVAL_DOCTYPES = ("Field Work Entry", "Harvest Entry")
PROCUREMENT_APPROVERS = {
	"Material Request": ("Crops User", "Crops Manager"),
	"Purchase Order": ("Purchase User", "Purchase Manager"),
}


def after_install():
	setup()


def after_migrate():
	setup()


def setup():
	"""Create the records agrims needs on every site. Safe to run again."""
	create_roles()
	create_harvest_uoms()
	create_employment_types()
	create_salary_components()
	create_accounting_dimensions()
	create_inventory_dimensions()
	for doctype in APPROVAL_DOCTYPES:
		create_approval_workflow(doctype)
	for doctype, (clerk, manager) in PROCUREMENT_APPROVERS.items():
		create_approval_workflow(doctype, clerk, manager, manager)
	create_custom_fields.execute()
	create_property_setters.execute()


def create_roles():
	for role in ROLES:
		if not frappe.db.exists("Role", role):
			frappe.get_doc({"doctype": "Role", "role_name": role, "desk_access": 1}).insert()


def create_harvest_uoms():
	for uom in HARVEST_UOMS:
		if not frappe.db.exists("UOM", uom):
			frappe.get_doc({"doctype": "UOM", "uom_name": uom}).insert()


def create_employment_types():
	for employment_type in EMPLOYMENT_TYPES:
		if not frappe.db.exists("Employment Type", employment_type):
			frappe.get_doc({"doctype": "Employment Type", "employee_type_name": employment_type}).insert()


def create_salary_components():
	for component, abbreviation in SALARY_COMPONENTS.items():
		if not frappe.db.exists("Salary Component", component):
			frappe.get_doc(
				{
					"doctype": "Salary Component",
					"salary_component": component,
					"salary_component_abbr": abbreviation,
					"type": "Earning",
				}
			).insert()


def create_accounting_dimensions():
	for doctype in ACCOUNTING_DIMENSIONS:
		if not frappe.db.exists("Accounting Dimension", {"document_type": doctype}):
			frappe.get_doc({"doctype": "Accounting Dimension", "document_type": doctype}).insert()
		add_missing_dimension_fields(frappe.get_doc("Accounting Dimension", {"document_type": doctype}))
	add_budget_against_options()


def add_budget_against_options():
	"""Let budgets be set against each agrims dimension.

	ERPNext adds the option only while it creates the dimension's fields, so a retried dimension misses it.
	"""
	name = "Budget-budget_against-options"
	if not frappe.db.exists("Property Setter", name):
		return
	setter = frappe.get_doc("Property Setter", name)
	options = setter.value.split("\n")
	missing = [doctype for doctype in ACCOUNTING_DIMENSIONS if doctype not in options]
	if missing:
		setter.value = "\n".join(options + missing)
		setter.save()
		frappe.clear_cache(doctype="Budget")


def add_missing_dimension_fields(dimension):
	"""Add the dimension field where it is missing.

	ERPNext adds the fields in background jobs; jobs for several dimensions run at once and fail.
	"""
	with_field = set(frappe.get_all("Custom Field", {"fieldname": dimension.fieldname}, pluck="dt"))
	missing = [doctype for doctype in get_doctypes_with_dimensions() if doctype not in with_field]
	if missing:
		make_dimension_in_accounting_doctypes(dimension, doclist=missing)


def create_inventory_dimensions():
	for doctype in INVENTORY_DIMENSIONS:
		if not frappe.db.exists("Inventory Dimension", {"reference_document": doctype}):
			frappe.get_doc(
				{
					"doctype": "Inventory Dimension",
					"reference_document": doctype,
					"dimension_name": doctype,
					"apply_to_all_doctypes": 1,
				}
			).insert()


def create_approval_workflow(
	doctype: str,
	clerk: str = "Crops User",
	manager: str = "Crops Manager",
	senior: str = "Crops Senior Manager",
):
	"""Clerk submits, manager approves or rejects; an amended entry needs the senior manager.

	Skipped when the doctype already has an active workflow, so a site's own workflow stays.
	"""
	if frappe.db.exists("Workflow", f"{doctype} Approval") or frappe.db.exists(
		"Workflow", {"document_type": doctype, "is_active": 1}
	):
		return
	for state, style in (
		("Draft", ""),
		("Pending Approval", "Warning"),
		("Approved", "Success"),
		("Rejected", "Danger"),
		("Cancelled", "Inverse"),
	):
		if not frappe.db.exists("Workflow State", state):
			frappe.get_doc(
				{"doctype": "Workflow State", "workflow_state_name": state, "style": style}
			).insert()
	for action in ("Submit for Approval", "Approve", "Reject", "Cancel"):
		if not frappe.db.exists("Workflow Action Master", action):
			frappe.get_doc({"doctype": "Workflow Action Master", "workflow_action_name": action}).insert()
	frappe.get_doc(
		{
			"doctype": "Workflow",
			"workflow_name": f"{doctype} Approval",
			"document_type": doctype,
			"is_active": 1,
			"send_email_alert": 0,
			"states": [
				{"state": "Draft", "doc_status": "0", "allow_edit": clerk},
				{"state": "Pending Approval", "doc_status": "0", "allow_edit": manager},
				{"state": "Rejected", "doc_status": "0", "allow_edit": clerk},
				{"state": "Approved", "doc_status": "1", "allow_edit": manager},
				{"state": "Cancelled", "doc_status": "2", "allow_edit": manager},
			],
			"transitions": [
				transition("Draft", "Submit for Approval", "Pending Approval", clerk),
				transition("Rejected", "Submit for Approval", "Pending Approval", clerk),
				transition("Pending Approval", "Approve", "Approved", manager, "not doc.amended_from"),
				transition("Pending Approval", "Approve", "Approved", senior, "doc.amended_from"),
				transition("Pending Approval", "Reject", "Rejected", manager),
				transition("Approved", "Cancel", "Cancelled", manager),
			],
		}
	).insert()


def transition(state, action, next_state, role, condition=None):
	return {
		"state": state,
		"action": action,
		"next_state": next_state,
		"allowed": role,
		"allow_self_approval": int(action not in ("Approve", "Reject")),
		"condition": condition,
	}
