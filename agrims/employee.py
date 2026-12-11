import frappe
from frappe import _


def validate_duplicate_registration(doc, method=None):
	"""Stop a second active Employee with the same name and date of birth."""
	duplicate = frappe.db.exists(
		"Employee",
		{
			"name": ("!=", doc.name),
			"status": "Active",
			"first_name": doc.first_name,
			"last_name": doc.last_name,
			"date_of_birth": doc.date_of_birth,
		},
	)
	if duplicate:
		frappe.throw(
			_("Employee {0} is already registered with the same name and date of birth.").format(duplicate)
		)
