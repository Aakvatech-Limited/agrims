import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt


class ProcessingEntry(Document):
	def validate(self):
		crop = frappe.get_cached_doc("Crop", self.crop)
		self.validate_stages(crop.get_produce_stages())
		if flt(self.output_kg) > flt(self.input_kg):
			frappe.throw(_("Output Kg cannot be more than Input Kg."))
		self.crop_year = crop.get_crop_year(self.processing_date)
		self.outturn_percent = flt(self.output_kg) / flt(self.input_kg) * 100 if flt(self.input_kg) else 0

	def validate_stages(self, stages: list):
		if self.from_stage not in stages or self.to_stage not in stages:
			frappe.throw(
				_("Set the produce stages of Crop {0} first, then pick from them.").format(self.crop)
			)
		if stages.index(self.to_stage) <= stages.index(self.from_stage):
			frappe.throw(_("To Stage must come after From Stage."))


@frappe.whitelist()
@frappe.validate_and_sanitize_search_inputs
def get_crop_stages(
	doctype: str, txt: str, searchfield: str, start: int, page_len: int, filters: dict
) -> list:
	"""Produce stages of the crop, in crop order."""
	crop = filters.get("crop")
	if not crop:
		return []
	frappe.has_permission("Crop", doc=crop, throw=True)
	stages = frappe.get_cached_doc("Crop", crop).get_produce_stages()
	return [[stage] for stage in stages if txt.lower() in stage.lower()][start : start + page_len]
