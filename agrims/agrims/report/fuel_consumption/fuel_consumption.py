from collections import defaultdict

import frappe
from frappe import _
from frappe.utils import flt


def execute(filters=None):
	filters = frappe._dict(filters or {})
	return get_columns(), get_data(filters)


def get_columns() -> list:
	return [
		{
			"fieldname": "vehicle",
			"label": _("Vehicle"),
			"fieldtype": "Link",
			"options": "Vehicle",
			"width": 140,
		},
		{"fieldname": "asset", "label": _("Machine"), "fieldtype": "Link", "options": "Asset", "width": 160},
		{"fieldname": "issues", "label": _("Issues"), "fieldtype": "Int", "width": 80},
		{"fieldname": "qty", "label": _("Fuel"), "fieldtype": "Float", "width": 100},
		{"fieldname": "first_reading", "label": _("First Reading"), "fieldtype": "Float", "width": 120},
		{"fieldname": "last_reading", "label": _("Last Reading"), "fieldtype": "Float", "width": 120},
		{"fieldname": "usage", "label": _("Km or Hours"), "fieldtype": "Float", "width": 110},
		{"fieldname": "fuel_per_unit", "label": _("Fuel per Km or Hour"), "fieldtype": "Float", "width": 150},
	]


def get_data(filters) -> list:
	issue_filters = {
		"docstatus": 1,
		"company": filters.company,
		"posting_date": ["between", [filters.from_date, filters.to_date]],
	}
	for field in ("estate", "vehicle", "asset"):
		if filters.get(field):
			issue_filters[field] = filters.get(field)
	issues = frappe.get_all(
		"Fuel Issue",
		filters=issue_filters,
		fields=["vehicle", "asset", "qty", "meter_reading"],
		order_by="posting_date, meter_reading",
	)
	groups = defaultdict(list)
	for issue in issues:
		groups[(issue.vehicle, issue.asset)].append(issue)
	return [get_row(vehicle, asset, rows) for (vehicle, asset), rows in groups.items()]


def get_row(vehicle, asset, issues: list) -> dict:
	"""Fuel per unit counts the fuel issued after the first reading, which covers the distance driven."""
	readings = [flt(issue.meter_reading) for issue in issues if flt(issue.meter_reading)]
	usage = max(readings) - min(readings) if readings else 0
	fuel_used = sum(flt(issue.qty) for issue in issues[1:])
	return {
		"vehicle": vehicle,
		"asset": asset,
		"issues": len(issues),
		"qty": sum(flt(issue.qty) for issue in issues),
		"first_reading": min(readings) if readings else None,
		"last_reading": max(readings) if readings else None,
		"usage": usage,
		"fuel_per_unit": fuel_used / usage if usage else None,
	}
