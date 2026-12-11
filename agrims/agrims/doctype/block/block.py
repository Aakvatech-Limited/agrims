import frappe
from frappe import _
from frappe.model.document import Document


class Block(Document):
	def validate(self):
		self.validate_variety_crop(self.crop, self.crop_variety)
		for event in self.block_events:
			self.validate_variety_crop(event.crop, event.crop_variety, event.idx)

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
