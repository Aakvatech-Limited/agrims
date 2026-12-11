import frappe


def set_estate_and_field_from_block(doc, method=None):
	"""Fill the Estate and Field dimensions from the Block on a document and its rows."""
	for row in [doc, *doc.get_all_children()]:
		if row.get("block") and row.meta.has_field("field") and row.meta.has_field("estate"):
			row.field, row.estate = frappe.get_cached_value("Block", row.block, ["field", "estate"])
