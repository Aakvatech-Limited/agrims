import re

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import add_days, add_years, getdate


class Crop(Document):
	def validate(self):
		if not 1 <= (self.crop_year_start_month or 1) <= 12:
			frappe.throw(_("Crop Year Start Month must be between 1 and 12."))
		for stages in (self.get_produce_types(), self.get_produce_stages(), self.get_nursery_stages()):
			if len(stages) != len(set(stages)):
				frappe.throw(_("Each produce type and stage can appear only once."))
		for row in self.produce_types:
			if row.receive_into_stock_on != "None" and not (row.item and row.warehouse):
				frappe.throw(
					_("Row {0}: set the Item and Warehouse to receive {1} into stock.").format(
						row.idx, row.produce_type
					)
				)

	def get_produce_types(self) -> list[str]:
		return [row.produce_type for row in self.produce_types]

	def get_produce_type(self, produce_type: str | None):
		"""The Produce Types row of a produce type, or None."""
		return next((row for row in self.produce_types if row.produce_type == produce_type), None)

	def get_produce_stages(self) -> list[str]:
		return [row.produce_stage for row in self.produce_stages]

	def get_nursery_stages(self) -> list[str]:
		return [row.nursery_stage for row in self.nursery_stages]

	def get_crop_year(self, date) -> str:
		"""Name of the crop year of a date: 2026, or 2026-2027 when the year starts mid-year."""
		date = getdate(date)
		start_month = self.crop_year_start_month or 1
		if start_month == 1:
			return str(date.year)
		start_year = date.year if date.month >= start_month else date.year - 1
		return f"{start_year}-{start_year + 1}"

	def get_crop_year_dates(self, crop_year: str) -> tuple:
		if not re.fullmatch(r"\d{4}(-\d{4})?", crop_year or ""):
			frappe.throw(_("Crop Year must look like 2026 or 2026-2027."))
		start_year = int(crop_year.split("-")[0])
		start = getdate(f"{start_year}-{(self.crop_year_start_month or 1):02d}-01")
		return start, add_days(add_years(start, 1), -1)
