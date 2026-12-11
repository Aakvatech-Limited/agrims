from typing import ClassVar

import frappe
from frappe import _
from frappe.core.doctype.user_permission.user_permission import get_user_permissions
from frappe.utils import flt

from agrims.costing import get_expenses

DASHBOARDS = {
	"Director": {
		"cards": (
			"harvest_kg",
			"total_cost",
			"cost_per_hectare",
			"mature_area",
			"immature_area",
			"output_kg",
		),
		"charts": ("harvest_by_month", "cost_by_month"),
	},
	"Finance": {
		"cards": ("total_cost", "cost_per_hectare", "activity_cost", "immature_area"),
		"charts": ("cost_by_month", "cost_by_activity"),
	},
	"Estate Manager": {
		"cards": (
			"harvest_kg",
			"field_work_entries",
			"mature_area",
			"immature_area",
			"seedlings_alive",
			"pest_reports",
		),
		"charts": ("harvest_by_block", "field_work_by_activity"),
	},
	"HR": {
		"cards": ("field_work_entries", "activity_cost", "harvest_kg"),
		"charts": ("field_work_by_activity", "cost_by_activity"),
	},
	"QC": {
		"cards": ("output_kg", "outturn", "pest_reports"),
		"charts": ("output_by_stage", "pests_by_block"),
	},
	"Sales/Export": {
		"cards": ("output_kg", "harvest_kg"),
		"charts": ("output_by_stage", "harvest_by_month"),
	},
}


@frappe.whitelist()
def get_dashboard(dashboard: str, filters: dict | str) -> dict:
	"""Cards and charts of one role dashboard, each limited to what the user may read."""
	if dashboard not in DASHBOARDS:
		frappe.throw(_("Unknown dashboard {0}.").format(dashboard))
	board = AgrimsDashboard(frappe._dict(frappe.parse_json(filters)))
	result = {
		"cards": [card for key in DASHBOARDS[dashboard]["cards"] if (card := board.get_card(key))],
		"charts": [chart for key in DASHBOARDS[dashboard]["charts"] if (chart := board.get_chart(key))],
	}
	for method in frappe.get_hooks("agrims_dashboard"):
		extra = frappe.get_attr(method)(dashboard, board.filters) or {}
		result["cards"] += extra.get("cards", [])
		result["charts"] += extra.get("charts", [])
	return result


class AgrimsDashboard:
	"""Figures for the dashboard filters: company, dates, and optional crop and estate."""

	@staticmethod
	def get_card_types() -> dict:
		return {
			"harvest_kg": (_("Harvested Kg"), "Float", "Harvest Entry"),
			"field_work_entries": (_("Field Work Entries"), "Int", "Field Work Entry"),
			"mature_area": (_("Mature Area (ha)"), "Float", "Block"),
			"immature_area": (_("Immature Area (ha)"), "Float", "Block"),
			"seedlings_alive": (_("Seedlings in Nursery"), "Int", "Nursery Batch"),
			"pest_reports": (_("Pest Scouting Reports"), "Int", "Pest Scouting"),
			"output_kg": (_("Processed Output Kg"), "Float", "Processing Entry"),
			"outturn": (_("Outturn %"), "Percent", "Processing Entry"),
			"total_cost": (_("Total Cost"), "Currency", "GL Entry"),
			"cost_per_hectare": (_("Cost per ha"), "Currency", "GL Entry"),
			"activity_cost": (_("Field Activity Cost"), "Currency", "GL Entry"),
		}

	@staticmethod
	def get_chart_types() -> dict:
		return {
			"harvest_by_month": (_("Harvested Kg by Month"), "bar", "Harvest Entry"),
			"harvest_by_block": (_("Harvested Kg by Block"), "bar", "Harvest Entry"),
			"field_work_by_activity": (_("Field Work Entries by Activity"), "bar", "Field Work Entry"),
			"output_by_stage": (_("Processed Output Kg by Stage"), "bar", "Processing Entry"),
			"pests_by_block": (_("Pest Scouting Reports by Block"), "bar", "Pest Scouting"),
			"cost_by_month": (_("Cost by Month"), "bar", "GL Entry"),
			"cost_by_activity": (_("Cost by Field Activity"), "bar", "GL Entry"),
		}

	DATE_FIELDS: ClassVar[dict] = {
		"Harvest Entry": "harvest_date",
		"Field Work Entry": "work_date",
		"Pest Scouting": "scouting_date",
		"Processing Entry": "processing_date",
	}

	def __init__(self, filters):
		if not (filters.company and filters.from_date and filters.to_date):
			frappe.throw(_("Company, From Date and To Date are required."))
		self.filters = filters

	def get_card(self, key: str) -> dict | None:
		label, fieldtype, doctype = self.get_card_types()[key]
		if not self.can_read(doctype):
			return None
		return {"key": key, "label": label, "fieldtype": fieldtype, "value": getattr(self, key)}

	def get_chart(self, key: str) -> dict | None:
		label, chart_type, doctype = self.get_chart_types()[key]
		if not self.can_read(doctype):
			return None
		rows = getattr(self, f"get_{key}")()
		return {
			"key": key,
			"title": label,
			"type": chart_type,
			"labels": [str(row[0] or _("Not set")) for row in rows],
			"values": [flt(row[1], 2) for row in rows],
		}

	def can_read(self, doctype: str) -> bool:
		if not frappe.has_permission(doctype, "read"):
			return False
		if doctype != "GL Entry":
			return True
		# Ledger figures come from a query builder query, which skips User Permissions:
		# each restricted dimension must be filtered to a permitted value.
		permissions = get_user_permissions()
		for field, link_doctype in (("company", "Company"), ("estate", "Estate"), ("crop", "Crop")):
			allowed = {permission.get("doc") for permission in permissions.get(link_doctype, [])}
			if allowed and self.filters.get(field) not in allowed:
				return False
		return True

	def get_filters(self, doctype: str) -> dict:
		filters = {"company": self.filters.company}
		if doctype in self.DATE_FIELDS:
			filters["docstatus"] = 1
			filters[self.DATE_FIELDS[doctype]] = ["between", [self.filters.from_date, self.filters.to_date]]
		for field in ("crop", "estate"):
			if self.filters.get(field):
				filters[field] = self.filters[field]
		return filters

	def get_total(self, doctype: str, function: str, field: str, **extra) -> float:
		filters = {**self.get_filters(doctype), **extra}
		rows = frappe.get_list(doctype, filters=filters, fields=[{function: field, "as": "total"}])
		return flt(rows[0].total) if rows else 0

	def get_grouped(self, doctype: str, field: str, function: str, value_field: str) -> list:
		return frappe.get_list(
			doctype,
			filters=self.get_filters(doctype),
			fields=[field, {function: value_field, "as": "total"}],
			group_by=field,
			order_by="total desc",
			limit=12,
			as_list=True,
		)

	def get_costs(self, group_by: tuple = ()) -> list:
		dimensions = {field: self.filters.get(field) for field in ("crop", "estate")}
		return get_expenses(
			self.filters.company, self.filters.from_date, self.filters.to_date, group_by, **dimensions
		)

	@property
	def harvest_kg(self) -> float:
		return self.get_total("Harvest Entry", "SUM", "total_kg")

	@property
	def field_work_entries(self) -> float:
		return self.get_total("Field Work Entry", "COUNT", "name")

	@property
	def mature_area(self) -> float:
		return self.get_total("Block", "SUM", "area_hectares", status="Mature")

	@property
	def immature_area(self) -> float:
		return self.get_total("Block", "SUM", "area_hectares", status="Immature")

	@property
	def seedlings_alive(self) -> float:
		return self.get_total("Nursery Batch", "SUM", "seedlings_alive", status="In Progress")

	@property
	def pest_reports(self) -> float:
		return self.get_total("Pest Scouting", "COUNT", "name")

	@property
	def output_kg(self) -> float:
		return self.get_total("Processing Entry", "SUM", "output_kg")

	@property
	def outturn(self) -> float:
		input_kg = self.get_total("Processing Entry", "SUM", "input_kg")
		return self.output_kg / input_kg * 100 if input_kg else 0

	@property
	def total_cost(self) -> float:
		return sum(flt(row.cost) for row in self.get_costs())

	@property
	def cost_per_hectare(self) -> float:
		area = self.mature_area + self.immature_area
		return self.total_cost / area if area else 0

	@property
	def activity_cost(self) -> float:
		return sum(flt(row.cost) for row in self.get_costs(("field_activity",)) if row.field_activity)

	def get_harvest_by_month(self) -> list:
		return self.get_monthly("Harvest Entry", "harvest_date", "total_kg")

	def get_harvest_by_block(self) -> list:
		return self.get_grouped("Harvest Entry", "block", "SUM", "total_kg")

	def get_field_work_by_activity(self) -> list:
		return self.get_grouped("Field Work Entry", "field_activity", "COUNT", "name")

	def get_output_by_stage(self) -> list:
		return self.get_grouped("Processing Entry", "to_stage", "SUM", "output_kg")

	def get_pests_by_block(self) -> list:
		return self.get_grouped("Pest Scouting", "block", "COUNT", "name")

	def get_cost_by_month(self) -> list:
		months = {}
		for row in self.get_costs(("posting_date",)):
			month = row.posting_date.strftime("%Y-%m")
			months[month] = months.get(month, 0) + flt(row.cost)
		return sorted(months.items())

	def get_cost_by_activity(self) -> list:
		rows = self.get_costs(("field_activity",))
		return sorted(
			((row.field_activity, row.cost) for row in rows if flt(row.cost)), key=lambda row: -row[1]
		)

	def get_monthly(self, doctype: str, date_field: str, value_field: str) -> list:
		months = {}
		for row in frappe.get_list(
			doctype, filters=self.get_filters(doctype), fields=[date_field, value_field]
		):
			month = row[date_field].strftime("%Y-%m")
			months[month] = months.get(month, 0) + flt(row[value_field])
		return sorted(months.items())
