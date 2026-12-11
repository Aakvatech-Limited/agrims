import frappe
from frappe import _
from frappe.model.document import Document


class Crew(Document):
	def validate(self):
		employees = [row.employee for row in self.members]
		duplicates = {employee for employee in employees if employees.count(employee) > 1}
		if duplicates:
			frappe.throw(_("Employees listed twice: {0}").format(", ".join(sorted(duplicates))))
