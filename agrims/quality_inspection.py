import frappe


def update_harvest_lot(doc, method=None):
	"""Show the result of a Quality Inspection of a Harvest Lot's stock receipt on the lot."""
	if doc.reference_type != "Stock Entry":
		return
	lot = frappe.db.get_value("Harvest Lot", {"stock_entry": doc.reference_name, "docstatus": 1})
	if not lot:
		return
	submitted = doc.docstatus == 1
	frappe.db.set_value(
		"Harvest Lot",
		lot,
		{
			"quality_inspection": doc.name if submitted else None,
			"quality_status": doc.status if submitted else None,
		},
	)
