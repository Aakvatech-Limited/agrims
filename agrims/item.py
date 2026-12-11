import frappe
from frappe import _


def validate_agrochemical(doc, method=None):
	"""Agrochemicals are tracked by batch and expiry date."""
	if doc.get("is_agrochemical") and not (doc.has_batch_no and doc.has_expiry_date):
		frappe.throw(_("Set Has Batch No and Has Expiry Date on agrochemical item {0}.").format(doc.name))
