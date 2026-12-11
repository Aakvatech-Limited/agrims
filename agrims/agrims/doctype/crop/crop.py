import re

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import add_days, add_years, getdate


class Crop(Document):
	def validate(self):
		if not 1 <= (self.crop_year_start_month or 1) <= 12:
			frappe.throw(_("Crop Year Start Month must be between 1 and 12."))
		stages = self.get_produce_stages()
		if len(stages) != len(set(stages)):
			frappe.throw(_("Each produce stage can appear only once."))

	def get_produce_types(self) -> list[str]:
		return [row.produce_type for row in self.produce_types]

	def get_produce_stages(self) -> list[str]:
		return [row.produce_stage for row in self.produce_stages]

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
