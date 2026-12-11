import frappe
from frappe import _
from frappe.utils import date_diff, today


def execute(filters=None):
	filters = frappe._dict(filters or {})
	return get_columns(), get_data(filters)


def get_columns() -> list:
	return [
		{"fieldname": "batch", "label": _("Batch"), "fieldtype": "Link", "options": "Batch", "width": 160},
		{"fieldname": "item", "label": _("Item"), "fieldtype": "Link", "options": "Item", "width": 180},
		{"fieldname": "qty", "label": _("Quantity"), "fieldtype": "Float", "width": 100},
		{"fieldname": "stock_uom", "label": _("UOM"), "fieldtype": "Link", "options": "UOM", "width": 80},
		{"fieldname": "expiry_date", "label": _("Expiry Date"), "fieldtype": "Date", "width": 110},
		{"fieldname": "days_to_expiry", "label": _("Days to Expiry"), "fieldtype": "Int", "width": 120},
	]


def get_data(filters) -> list:
	"""Agrochemical batches still in stock, soonest expiry first."""
	batch = frappe.qb.DocType("Batch")
	item = frappe.qb.DocType("Item")
	query = (
		frappe.qb.from_(batch)
		.join(item)
		.on(batch.item == item.name)
		.select(
			batch.name.as_("batch"),
			batch.item,
			batch.batch_qty.as_("qty"),
			batch.stock_uom,
			batch.expiry_date,
		)
		.where(item.is_agrochemical == 1)
		.where(batch.batch_qty > 0)
		.where(batch.disabled == 0)
		.orderby(batch.expiry_date)
	)
	if filters.item:
		query = query.where(batch.item == filters.item)
	rows = query.run(as_dict=True)
	for row in rows:
		row.days_to_expiry = date_diff(row.expiry_date, today()) if row.expiry_date else None
	if filters.within_days:
		rows = [
			r for r in rows if r.days_to_expiry is not None and r.days_to_expiry <= int(filters.within_days)
		]
	return rows
