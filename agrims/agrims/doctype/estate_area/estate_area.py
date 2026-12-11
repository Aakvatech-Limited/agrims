import frappe
from frappe import _
from frappe.model.document import Document


class EstateArea(Document):
	def validate(self):
		if (
			self.cost_center
			and frappe.db.get_value("Cost Center", self.cost_center, "company") != self.company
		):
			frappe.throw(
				_("Cost Center {0} does not belong to company {1}.").format(self.cost_center, self.company)
			)
