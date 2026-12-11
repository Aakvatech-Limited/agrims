import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import getdate


class FieldWorkPlan(Document):
	def validate(self):
		if getdate(self.from_date) > getdate(self.to_date):
			frappe.throw(_("From Date must be on or before To Date."))
		for row in self.activities:
			self.validate_block_estate(row)
			self.validate_activity_crop(row)
			if row.planned_date and not getdate(self.from_date) <= getdate(row.planned_date) <= getdate(
				self.to_date
			):
				frappe.throw(_("Row {0}: planned date is outside the plan period.").format(row.idx))
		for row in self.materials:
			if row.block:
				self.validate_block_estate(row)

	def on_submit(self):
		self.db_set("approved_by", frappe.session.user)

	def validate_block_estate(self, row):
		if frappe.get_cached_value("Block", row.block, "estate") != self.estate:
			frappe.throw(
				_("Row {0}: block {1} is not in estate {2}.").format(row.idx, row.block, self.estate)
			)

	def validate_activity_crop(self, row):
		crop, stage = frappe.get_cached_value("Block", row.block, ["crop", "status"])
		if not frappe.get_cached_doc("Field Activity", row.field_activity).is_applicable(crop, stage):
			frappe.throw(
				_("Row {0}: activity {1} does not apply to {2} blocks at the {3} stage.").format(
					row.idx, row.field_activity, crop, stage
				)
			)
