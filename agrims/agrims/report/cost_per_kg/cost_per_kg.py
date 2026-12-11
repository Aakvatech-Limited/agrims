from collections import defaultdict

import frappe
from frappe import _
from frappe.query_builder.functions import Sum
from frappe.utils import flt

from agrims.agrims.doctype.block.block import get_immature_blocks
from agrims.costing import get_block_areas, get_expenses


def execute(filters=None):
	filters = frappe._dict(filters or {})
	return get_columns(), CropYearCost(filters).get_rows()


def get_columns() -> list:
	return [
		{
			"fieldname": "stage",
			"label": _("Stage"),
			"fieldtype": "Link",
			"options": "Produce Stage",
			"width": 130,
		},
		{"fieldname": "lot", "label": _("Lot"), "fieldtype": "Data", "width": 130},
		{"fieldname": "grade", "label": _("Grade"), "fieldtype": "Data", "width": 100},
		{"fieldname": "kg", "label": _("Kg"), "fieldtype": "Float", "width": 110},
		{"fieldname": "cost", "label": _("Cost"), "fieldtype": "Currency", "width": 140},
		{"fieldname": "cost_per_kg", "label": _("Cost per Kg"), "fieldtype": "Currency", "width": 130},
	]


class CropYearCost:
	"""Load a crop year's cost onto harvested kg, then onto each lot by the harvest it took in."""

	def __init__(self, filters):
		self.filters = filters
		self.crop = frappe.get_doc("Crop", filters.crop)
		self.from_date, self.to_date = self.crop.get_crop_year_dates(filters.crop_year)

	@property
	def total_cost(self) -> float:
		immature = get_immature_blocks(self.filters.company)
		direct = get_expenses(
			self.filters.company,
			self.from_date,
			self.to_date,
			group_by=("block",),
			crop=self.crop.name,
			estate=self.filters.estate,
		)
		direct_cost = sum(flt(row.cost) for row in direct if row.block not in immature)
		shared = get_expenses(
			self.filters.company, self.from_date, self.to_date, crop="", estate=self.filters.estate
		)
		return direct_cost + flt(shared[0].cost) * self.shared_cost_ratio

	@property
	def shared_cost_ratio(self) -> float:
		if frappe.db.get_single_value("Agrims Settings", "shared_cost_basis") == "Harvested Kg":
			crop_kg, all_kg = self.get_harvested_kg(self.crop.name), self.get_harvested_kg(None)
			return crop_kg / all_kg if all_kg else 0
		blocks = get_block_areas(self.filters.company, estate=self.filters.estate)
		all_area = sum(flt(block.area_hectares) for block in blocks)
		crop_area = sum(flt(block.area_hectares) for block in blocks if block.crop == self.crop.name)
		return crop_area / all_area if all_area else 0

	def get_harvested_kg(self, crop) -> float:
		filters = {
			"docstatus": 1,
			"company": self.filters.company,
			"harvest_date": ["between", [self.from_date, self.to_date]],
		}
		for field, value in (("crop", crop), ("estate", self.filters.estate)):
			if value:
				filters[field] = value
		entries = frappe.get_all("Harvest Entry", filters=filters, fields=["total_kg", "weighed_kg"])
		return sum(flt(entry.weighed_kg) or flt(entry.total_kg) for entry in entries)

	def get_rows(self) -> list:
		cost, harvested_kg = self.total_cost, self.get_harvested_kg(self.crop.name)
		stages = self.crop.get_produce_stages()
		rows = [self.make_row(stages[0] if stages else _("Harvest"), None, None, harvested_kg, cost)]
		if not harvested_kg or not stages:
			return rows
		outputs = self.get_outputs()
		lot_costs = {lot: cost * kg / harvested_kg for lot, kg in self.get_lot_harvest_kg(stages[0]).items()}
		for stage in stages[1:]:
			rows += self.get_stage_rows(stage, outputs, lot_costs)
		return rows

	def get_stage_rows(self, stage: str, outputs: list, lot_costs: dict) -> list:
		stage_outputs = [row for row in outputs if row.to_stage == stage and row.lot in lot_costs]
		lot_kg = defaultdict(float)
		for row in stage_outputs:
			lot_kg[row.lot] += flt(row.kg)
		return [
			self.make_row(
				stage, row.lot, row.grade, row.kg, lot_costs[row.lot] * flt(row.kg) / lot_kg[row.lot]
			)
			for row in stage_outputs
			if lot_kg[row.lot]
		]

	def get_outputs(self) -> list:
		entry = frappe.qb.DocType("Processing Entry")
		return (
			self.filter_entries(frappe.qb.from_(entry), entry)
			.select(entry.to_stage, entry.lot, entry.grade, Sum(entry.output_kg).as_("kg"))
			.groupby(entry.to_stage, entry.lot, entry.grade)
			.orderby(entry.lot)
			.run(as_dict=True)
		)

	def get_lot_harvest_kg(self, first_stage: str) -> dict:
		entry = frappe.qb.DocType("Processing Entry")
		rows = (
			self.filter_entries(frappe.qb.from_(entry), entry)
			.select(entry.lot, Sum(entry.input_kg).as_("kg"))
			.where(entry.from_stage == first_stage)
			.groupby(entry.lot)
			.run(as_dict=True)
		)
		return {row.lot: flt(row.kg) for row in rows}

	def filter_entries(self, query, entry):
		query = (
			query.where(entry.docstatus == 1)
			.where(entry.company == self.filters.company)
			.where(entry.crop == self.crop.name)
			.where(entry.crop_year == self.filters.crop_year)
		)
		return query.where(entry.estate == self.filters.estate) if self.filters.estate else query

	@staticmethod
	def make_row(stage, lot, grade, kg, cost) -> dict:
		return {
			"stage": stage,
			"lot": lot,
			"grade": grade,
			"kg": kg,
			"cost": cost,
			"cost_per_kg": cost / kg if kg else None,
		}
