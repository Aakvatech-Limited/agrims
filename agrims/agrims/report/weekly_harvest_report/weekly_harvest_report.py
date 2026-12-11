import frappe
from frappe import _
from frappe.query_builder.functions import Count, Sum

GROUP_FIELDS = {
	"Worker": ("employee", "Employee"),
	"Block": ("block", "Block"),
	"Field": ("field", "Field"),
	"Estate": ("estate", "Estate"),
	"Crop": ("crop", "Crop"),
}


def execute(filters=None):
	filters = frappe._dict(filters or {})
	fieldname, doctype = GROUP_FIELDS[filters.group_by or "Worker"]
	entry = frappe.qb.DocType("Harvest Entry")
	worker = frappe.qb.DocType("Harvest Entry Worker")
	group = worker.employee if fieldname == "employee" else entry[fieldname]
	query = (
		frappe.qb.from_(worker)
		.join(entry)
		.on(worker.parent == entry.name)
		.select(
			group.as_("group_value"),
			entry.crop,
			entry.produce_type,
			entry.harvest_uom,
			Sum(worker.quantity).as_("quantity"),
			Sum(worker.kg).as_("kg"),
			Count(entry.name).distinct().as_("entries"),
		)
		.where(entry.docstatus == 1)
		.where(entry.company == filters.company)
		.where(entry.harvest_date[filters.from_date : filters.to_date])
		.groupby(group, entry.crop, entry.produce_type, entry.harvest_uom)
		.orderby(group)
	)
	if filters.estate:
		query = query.where(entry.estate == filters.estate)
	if filters.crop:
		query = query.where(entry.crop == filters.crop)
	return get_columns(filters.group_by or "Worker", doctype), query.run(as_dict=True)


def get_columns(group_by: str, doctype: str) -> list[dict]:
	return [
		{
			"fieldname": "group_value",
			"label": _(group_by),
			"fieldtype": "Link",
			"options": doctype,
			"width": 180,
		},
		{"fieldname": "crop", "label": _("Crop"), "fieldtype": "Link", "options": "Crop", "width": 110},
		{"fieldname": "produce_type", "label": _("Produce Type"), "fieldtype": "Data", "width": 110},
		{
			"fieldname": "harvest_uom",
			"label": _("Harvest UOM"),
			"fieldtype": "Link",
			"options": "UOM",
			"width": 100,
		},
		{"fieldname": "quantity", "label": _("Quantity"), "fieldtype": "Float", "width": 110},
		{"fieldname": "kg", "label": _("Kg"), "fieldtype": "Float", "width": 110},
		{"fieldname": "entries", "label": _("Entries"), "fieldtype": "Int", "width": 80},
	]
