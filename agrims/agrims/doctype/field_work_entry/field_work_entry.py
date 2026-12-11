import frappe
from frappe import _
from frappe.model.document import Document

from agrims.dimensions import set_estate_and_field_from_block


class FieldWorkEntry(Document):
	def validate(self):
		set_estate_and_field_from_block(self)
		self.validate_activity_applies_to_block()
		self.validate_plan_estate()
		if self.start_time and self.end_time and self.end_time < self.start_time:
			frappe.throw(_("End Time must be after Start Time."))
		employees = [row.employee for row in self.workers]
		if len(employees) != len(set(employees)):
			frappe.throw(_("A worker is listed more than once."))

	def on_submit(self):
		self.db_set("approved_by", frappe.session.user)

	def validate_activity_applies_to_block(self):
		stage = frappe.get_cached_value("Block", self.block, "status")
		if not frappe.get_cached_doc("Field Activity", self.field_activity).is_applicable(self.crop, stage):
			frappe.throw(
				_("Activity {0} does not apply to {1} blocks at the {2} stage.").format(
					self.field_activity, self.crop, stage
				)
			)

	def validate_plan_estate(self):
		if (
			self.field_work_plan
			and frappe.db.get_value("Field Work Plan", self.field_work_plan, "estate") != self.estate
		):
			frappe.throw(_("Field Work Plan {0} is for another estate.").format(self.field_work_plan))
