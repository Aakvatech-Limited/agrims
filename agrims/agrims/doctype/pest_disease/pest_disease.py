import frappe
from frappe.model.document import Document


class PestDisease(Document):
	def affects(self, crop: str) -> bool:
		"""True when the pest or disease affects the crop; no rows means every crop."""
		return not self.crops or any(row.crop == crop for row in self.crops)


@frappe.whitelist()
@frappe.validate_and_sanitize_search_inputs
def get_pest_diseases_for_crop(
	doctype: str, txt: str, searchfield: str, start: int, page_len: int, filters: dict | None
):
	"""Link search: enabled pests and diseases for the crop, or for every crop."""
	frappe.has_permission("Pest Disease", "read", throw=True)
	pest = frappe.qb.DocType("Pest Disease")
	crop_row = frappe.qb.DocType("Pest Disease Crop")
	crop = (filters or {}).get("crop")
	for_crop = pest.name.isin(frappe.qb.from_(crop_row).select(crop_row.parent).where(crop_row.crop == crop))
	any_crop = pest.name.notin(frappe.qb.from_(crop_row).select(crop_row.parent))
	return (
		frappe.qb.from_(pest)
		.select(pest.name, pest.category)
		.where(pest.disabled == 0)
		.where(pest.name.like(f"%{txt}%"))
		.where(for_crop | any_crop)
		.orderby(pest.name)
		.limit(page_len)
		.offset(start)
		.run()
	)
