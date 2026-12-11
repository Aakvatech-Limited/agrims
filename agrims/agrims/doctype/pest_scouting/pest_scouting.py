import frappe
from frappe import _
from frappe.model.document import Document

from agrims.dimensions import set_estate_and_field_from_block


class PestScouting(Document):
	def validate(self):
		set_estate_and_field_from_block(self)
		for row in self.observations:
			if not frappe.get_cached_doc("Pest Disease", row.pest_disease).affects(self.crop):
				frappe.throw(
					_("Row {0}: {1} is not listed for crop {2}.").format(row.idx, row.pest_disease, self.crop)
				)
