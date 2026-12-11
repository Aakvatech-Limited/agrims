import frappe
from frappe import _
from frappe.query_builder.functions import Sum
from frappe.utils import flt, today

from agrims.costing import get_expenses


def execute(filters=None):
	filters = frappe._dict(filters or {})
	return get_columns(), get_data(filters)


def get_columns() -> list:
	currency = {"fieldtype": "Currency", "width": 130}
	return [
		{
			"fieldname": "name",
			"label": _("Nursery Batch"),
			"fieldtype": "Link",
			"options": "Nursery Batch",
			"width": 150,
		},
		{"fieldname": "crop", "label": _("Crop"), "fieldtype": "Link", "options": "Crop", "width": 110},
		{
			"fieldname": "crop_variety",
			"label": _("Variety"),
			"fieldtype": "Link",
			"options": "Crop Variety",
			"width": 130,
		},
		{"fieldname": "status", "label": _("Status"), "fieldtype": "Data", "width": 100},
		{"fieldname": "seeds_sown", "label": _("Seeds Sown"), "fieldtype": "Int", "width": 100},
		{"fieldname": "seedlings_alive", "label": _("Alive"), "fieldtype": "Int", "width": 90},
		{"fieldname": "survival_percent", "label": _("Survival %"), "fieldtype": "Percent", "width": 100},
		{"fieldname": "nursery_cost", "label": _("Nursery Cost"), **currency},
		{"fieldname": "cost_per_seedling", "label": _("Cost per Seedling"), **currency},
		{"fieldname": "issued", "label": _("Issued"), "fieldtype": "Int", "width": 90},
	]


def get_data(filters) -> list:
	batch_filters = {"company": filters.company}
	for field in ("crop", "estate", "status"):
		if filters.get(field):
			batch_filters[field] = filters.get(field)
	batches = frappe.get_all(
		"Nursery Batch",
		filters=batch_filters,
		fields=[
			"name",
			"crop",
			"crop_variety",
			"status",
			"seeds_sown",
			"seedlings_alive",
			"nursery_cost",
			"cost_per_seedling",
			"start_date",
			"batch_no",
		],
		order_by="start_date desc",
	)
	issued = get_issued([batch.batch_no for batch in batches if batch.batch_no])
	for batch in batches:
		if batch.status == "In Progress":
			batch.nursery_cost = flt(
				get_expenses(filters.company, batch.start_date, today(), nursery_batch=batch.name)[0].cost
			)
			batch.cost_per_seedling = (
				batch.nursery_cost / batch.seedlings_alive if batch.seedlings_alive else None
			)
		batch.survival_percent = (
			flt(batch.seedlings_alive) / batch.seeds_sown * 100 if batch.seeds_sown else None
		)
		batch.issued = issued.get(batch.batch_no, 0)
	return batches


def get_issued(batch_numbers: list) -> dict:
	if not batch_numbers:
		return {}
	entry = frappe.qb.DocType("Stock Entry")
	row = frappe.qb.DocType("Stock Entry Detail")
	rows = (
		frappe.qb.from_(row)
		.join(entry)
		.on(row.parent == entry.name)
		.select(row.batch_no, Sum(row.qty).as_("qty"))
		.where(entry.docstatus == 1)
		.where(entry.stock_entry_type == "Material Issue")
		.where(row.batch_no.isin(batch_numbers))
		.groupby(row.batch_no)
		.run(as_dict=True)
	)
	return {r.batch_no: flt(r.qty) for r in rows}
