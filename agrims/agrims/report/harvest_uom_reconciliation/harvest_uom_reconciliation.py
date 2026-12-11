import frappe
from frappe import _
from frappe.query_builder import Case
from frappe.query_builder.functions import Sum
from frappe.utils import flt


def execute(filters=None):
	filters = frappe._dict(filters or {})
	entry = frappe.qb.DocType("Harvest Entry")
	query = (
		frappe.qb.from_(entry)
		.select(
			entry.harvest_date,
			entry.block,
			entry.crop,
			entry.harvest_uom,
			Sum(entry.total_quantity).as_("quantity"),
			Sum(entry.total_kg).as_("counted_kg"),
			Sum(entry.weighed_kg).as_("weighed_kg"),
			Sum(Case().when(entry.weighed_kg > 0, entry.total_kg).else_(0)).as_("counted_kg_weighed"),
			Sum(Case().when(entry.weighed_kg > 0, entry.total_quantity).else_(0)).as_("quantity_weighed"),
		)
		.where(entry.docstatus == 1)
		.where(entry.company == filters.company)
		.where(entry.harvest_date[filters.from_date : filters.to_date])
		.groupby(entry.harvest_date, entry.block, entry.crop, entry.harvest_uom)
		.orderby(entry.harvest_date)
		.orderby(entry.block)
	)
	if filters.estate:
		query = query.where(entry.estate == filters.estate)
	if filters.crop:
		query = query.where(entry.crop == filters.crop)
	data = query.run(as_dict=True)
	for row in data:
		# Only entries with a weight are compared, so unweighed entries do not skew the difference.
		weighed = flt(row.pop("quantity_weighed"))
		row.difference_kg = flt(row.weighed_kg) - flt(row.pop("counted_kg_weighed")) if weighed else None
		row.kg_per_unit = flt(row.weighed_kg) / weighed if weighed else None
	return get_columns(), data


def get_columns() -> list[dict]:
	return [
		{"fieldname": "harvest_date", "label": _("Date"), "fieldtype": "Date", "width": 100},
		{"fieldname": "block", "label": _("Block"), "fieldtype": "Link", "options": "Block", "width": 110},
		{"fieldname": "crop", "label": _("Crop"), "fieldtype": "Link", "options": "Crop", "width": 100},
		{
			"fieldname": "harvest_uom",
			"label": _("Harvest UOM"),
			"fieldtype": "Link",
			"options": "UOM",
			"width": 100,
		},
		{"fieldname": "quantity", "label": _("Count"), "fieldtype": "Float", "width": 90},
		{"fieldname": "counted_kg", "label": _("Counted Kg"), "fieldtype": "Float", "width": 110},
		{"fieldname": "weighed_kg", "label": _("Weighed Kg"), "fieldtype": "Float", "width": 110},
		{"fieldname": "difference_kg", "label": _("Difference Kg"), "fieldtype": "Float", "width": 120},
		{"fieldname": "kg_per_unit", "label": _("Actual Kg per Unit"), "fieldtype": "Float", "width": 140},
	]
