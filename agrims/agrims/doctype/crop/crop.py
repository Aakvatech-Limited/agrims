from frappe.model.document import Document


class Crop(Document):
	def get_produce_types(self) -> list[str]:
		return [row.produce_type for row in self.produce_types]
