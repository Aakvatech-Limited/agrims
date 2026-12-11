import frappe
from frappe import _
from frappe.utils import flt

from agrims.costing import get_block_areas, get_expenses

GROUP_FIELDS = {"Crop": "crop", "Estate": "estate", "Block": "block", "Activity": "field_activity"}


def execute(filters=None):
	filters = frappe._dict(filters or {})
	return get_columns(filters), get_data(filters)


def get_columns(filters) -> list:
	group = filters.group_by or "Block"
	link = {"Activity": "Field Activity", "Month": None}.get(group, group)
	return [
		{
			"fieldname": "group",
			"label": _(group),
			"fieldtype": "Link" if link else "Data",
			"options": link,
			"width": 180,
		},
		{"fieldname": "cost", "label": _("Cost"), "fieldtype": "Currency", "width": 140},
		{"fieldname": "area", "label": _("Area (ha)"), "fieldtype": "Float", "width": 110},
		{"fieldname": "cost_per_hectare", "label": _("Cost per ha"), "fieldtype": "Currency", "width": 140},
	]


def get_data(filters) -> list:
	group = filters.group_by or "Block"
	blocks = get_block_areas(filters.company, estate=filters.estate, crop=filters.crop, name=filters.block)
	scope_area = sum(flt(block.area_hectares) for block in blocks)
	rows = [row for row in get_costs(filters, group) if flt(row.cost)]
	for row in rows:
		row.area = get_group_area(group, row.group, blocks, scope_area)
		row.cost_per_hectare = flt(row.cost) / row.area if row.area else None
		row.group = row.group or _("Not allocated")
	return sorted(rows, key=lambda row: str(row.group or ""))


def get_costs(filters, group: str) -> list:
	dimensions = {"estate": filters.estate, "crop": filters.crop, "block": filters.block}
	dimensions["field_activity"] = filters.field_activity
	if group == "Month":
		return get_monthly_costs(filters, dimensions)
	field = GROUP_FIELDS[group]
	rows = get_expenses(filters.company, filters.from_date, filters.to_date, (field,), **dimensions)
	for row in rows:
		row.group = row.pop(field)
	return rows


def get_monthly_costs(filters, dimensions) -> list:
	rows = get_expenses(filters.company, filters.from_date, filters.to_date, ("posting_date",), **dimensions)
	months = {}
	for row in rows:
		month = row.posting_date.strftime("%Y-%m")
		months[month] = months.get(month, 0) + flt(row.cost)
	return [frappe._dict(group=month, cost=cost) for month, cost in months.items()]


def get_group_area(group: str, value, blocks: list, scope_area: float) -> float:
	"""Area behind a row: its own blocks for crop, estate and block; the whole scope otherwise."""
	if group in ("Activity", "Month"):
		return scope_area
	if not value:
		return 0
	field = GROUP_FIELDS[group]
	key = "name" if field == "block" else field
	return sum(flt(block.area_hectares) for block in blocks if block[key] == value)
