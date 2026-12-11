import frappe
from frappe import _
from frappe.model.document import Document


class FieldActivity(Document):
	def validate(self):
		seen = set()
		for row in self.crops:
			key = (row.crop, row.crop_stage or "")
			if key in seen:
				frappe.throw(_("Row {0}: crop {1} and stage {2} are listed twice.").format(row.idx, *key))
			seen.add(key)

	def is_applicable(self, crop: str, crop_stage: str | None = None) -> bool:
		"""True when the activity applies to the crop and stage; no rows means every crop."""
		if not self.crops:
			return True
		return any(row.crop == crop and row.crop_stage in (None, "", crop_stage) for row in self.crops)
