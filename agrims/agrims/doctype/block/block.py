import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import add_months, getdate, today


class Block(Document):
	def validate(self):
		self.validate_variety_crop(self.crop, self.crop_variety)
		for event in self.block_events:
			self.validate_variety_crop(event.crop, event.crop_variety, event.idx)
		self.set_maturity_date()

	def set_maturity_date(self):
		months = self.crop and frappe.db.get_value("Crop", self.crop, "immature_period_months")
		self.maturity_date = add_months(self.planting_date, months) if self.planting_date and months else None
		if (
			self.status == "Immature"
			and self.maturity_date
			and getdate(self.maturity_date) <= getdate(today())
		):
			self.status = "Mature"

	def validate_variety_crop(self, crop: str, crop_variety: str, row: int | None = None):
		if not crop_variety:
			return
		variety_crop = frappe.db.get_value("Crop Variety", crop_variety, "crop")
		if variety_crop == crop:
			return
		message = _("Crop Variety {0} belongs to crop {1}, not {2}.").format(crop_variety, variety_crop, crop)
		if row:
			message = _("Row {0}: {1}").format(row, message)
		frappe.throw(message)


def mature_blocks():
	"""Daily: mark Immature blocks Mature once their maturity date has passed."""
	for name in frappe.get_all(
		"Block", filters={"status": "Immature", "maturity_date": ["<=", today()]}, pluck="name"
	):
		frappe.db.set_value("Block", name, "status", "Mature")


def get_immature_blocks(company: str) -> set:
	return set(frappe.get_all("Block", filters={"company": company, "status": "Immature"}, pluck="name"))
