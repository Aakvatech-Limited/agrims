import frappe
from erpnext.accounts.doctype.accounting_dimension.accounting_dimension import (
	get_doctypes_with_dimensions,
	make_dimension_in_accounting_doctypes,
)

from agrims.patches import create_custom_fields, create_property_setters

ROLES = ("Crops Manager", "Crops User")
HARVEST_UOMS = ("Debe",)
EMPLOYMENT_TYPES = ("Permanent", "Casual", "Piece-rate")
ACCOUNTING_DIMENSIONS = ("Estate", "Field", "Block")
INVENTORY_DIMENSIONS = ("Estate", "Field")


def after_install():
	setup()


def after_migrate():
	setup()


def setup():
	"""Create the records agrims needs on every site. Safe to run again."""
	create_roles()
	create_harvest_uoms()
	create_employment_types()
	create_accounting_dimensions()
	create_inventory_dimensions()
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
