import frappe
from erpnext.accounts.doctype.accounting_dimension.accounting_dimension import (
	get_doctypes_with_dimensions,
	make_dimension_in_accounting_doctypes,
)

from agrims.patches import create_custom_fields, create_property_setters

ROLES = ("Crops Senior Manager", "Crops Manager", "Crops User")
HARVEST_UOMS = ("Debe",)
EMPLOYMENT_TYPES = ("Permanent", "Casual", "Piece-rate")
ACCOUNTING_DIMENSIONS = ("Estate", "Field", "Block", "Field Activity", "Crop")
INVENTORY_DIMENSIONS = ("Estate", "Field")
SALARY_COMPONENTS = {"Piece Rate Pay": "PRP"}
APPROVAL_DOCTYPES = ("Field Work Entry", "Harvest Entry")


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


def create_approval_workflow(doctype: str):
	"""Clerk submits, manager approves or rejects; an amended entry needs the senior manager."""
	if frappe.db.exists("Workflow", f"{doctype} Approval"):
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
				{"state": "Draft", "doc_status": "0", "allow_edit": "Crops User"},
				{"state": "Pending Approval", "doc_status": "0", "allow_edit": "Crops Manager"},
				{"state": "Rejected", "doc_status": "0", "allow_edit": "Crops User"},
				{"state": "Approved", "doc_status": "1", "allow_edit": "Crops Manager"},
				{"state": "Cancelled", "doc_status": "2", "allow_edit": "Crops Manager"},
			],
			"transitions": [
				transition("Draft", "Submit for Approval", "Pending Approval", "Crops User"),
				transition("Rejected", "Submit for Approval", "Pending Approval", "Crops User"),
				transition(
					"Pending Approval", "Approve", "Approved", "Crops Manager", "not doc.amended_from"
				),
				transition(
					"Pending Approval", "Approve", "Approved", "Crops Senior Manager", "doc.amended_from"
				),
				transition("Pending Approval", "Reject", "Rejected", "Crops Manager"),
				transition("Approved", "Cancel", "Cancelled", "Crops Manager"),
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
