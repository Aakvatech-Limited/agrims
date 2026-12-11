import frappe
from frappe import _
from frappe.query_builder.functions import Coalesce, Sum
from frappe.utils import flt


def execute(filters=None):
	filters = frappe._dict(filters or {})
	planned = get_planned_quantities(filters)
	actual = get_actual_quantities(filters)
	data = []
	for block, activity in sorted(set(planned) | set(actual)):
		plan_row = planned.get((block, activity), {})
		actual_row = actual.get((block, activity), {})
		planned_quantity = flt(plan_row.get("quantity"))
		actual_quantity = flt(actual_row.get("quantity"))
		data.append(
			{
				"block": block,
				"field_activity": activity,
				"uom": plan_row.get("uom") or actual_row.get("uom"),
				"planned_quantity": planned_quantity,
				"actual_quantity": actual_quantity,
				"variance": actual_quantity - planned_quantity,
				"completion": actual_quantity / planned_quantity * 100 if planned_quantity else None,
			}
		)
	return get_columns(), data


def get_planned_quantities(filters) -> dict:
	plan = frappe.qb.DocType("Field Work Plan")
	row = frappe.qb.DocType("Field Work Plan Activity")
	query = (
		frappe.qb.from_(row)
		.join(plan)
		.on(row.parent == plan.name)
		.select(row.block, row.field_activity, row.uom, Sum(row.planned_quantity).as_("quantity"))
		.where(plan.docstatus == 1)
		.where(plan.company == filters.company)
		.where(Coalesce(row.planned_date, plan.from_date)[filters.from_date : filters.to_date])
		.groupby(row.block, row.field_activity, row.uom)
	)
	if filters.estate:
		query = query.where(plan.estate == filters.estate)
	return {(r.block, r.field_activity): r for r in query.run(as_dict=True)}


def get_actual_quantities(filters) -> dict:
	entry = frappe.qb.DocType("Field Work Entry")
	query = (
		frappe.qb.from_(entry)
		.select(entry.block, entry.field_activity, entry.uom, Sum(entry.quantity).as_("quantity"))
		.where(entry.docstatus == 1)
		.where(entry.company == filters.company)
		.where(entry.work_date[filters.from_date : filters.to_date])
		.groupby(entry.block, entry.field_activity, entry.uom)
	)
	if filters.estate:
		query = query.where(entry.estate == filters.estate)
	return {(r.block, r.field_activity): r for r in query.run(as_dict=True)}


def get_columns() -> list[dict]:
	return [
		{"fieldname": "block", "label": _("Block"), "fieldtype": "Link", "options": "Block", "width": 120},
		{
			"fieldname": "field_activity",
			"label": _("Activity"),
			"fieldtype": "Link",
			"options": "Field Activity",
			"width": 180,
		},
		{"fieldname": "uom", "label": _("UOM"), "fieldtype": "Link", "options": "UOM", "width": 90},
		{"fieldname": "planned_quantity", "label": _("Planned"), "fieldtype": "Float", "width": 110},
		{"fieldname": "actual_quantity", "label": _("Actual"), "fieldtype": "Float", "width": 110},
		{"fieldname": "variance", "label": _("Variance"), "fieldtype": "Float", "width": 110},
		{"fieldname": "completion", "label": _("Completion %"), "fieldtype": "Percent", "width": 120},
	]
