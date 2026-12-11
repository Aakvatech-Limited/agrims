import frappe
from frappe import _
from frappe.model.document import Document
from frappe.query_builder import Order
from frappe.query_builder.functions import IfNull


class WorkRate(Document):
	def validate(self):
		if self.rate_for == "Field Activity":
			self.harvest_uom = None
		else:
			self.field_activity = None
		self.validate_duplicate()

	def on_submit(self):
		self.db_set("approved_by", frappe.session.user)

	def validate_duplicate(self):
		duplicate = frappe.db.exists(
			"Work Rate",
			{
				"name": ("!=", self.name),
				"docstatus": 1,
				"company": self.company,
				"field_activity": self.field_activity,
				"harvest_uom": self.harvest_uom,
				"crop": self.crop,
				"effective_from": self.effective_from,
			},
		)
		if duplicate:
			frappe.throw(
				_("Work Rate {0} already sets this rate from {1}.").format(duplicate, self.effective_from)
			)


def get_work_rate(
	company: str,
	date: str,
	crop: str | None = None,
	field_activity: str | None = None,
	harvest_uom: str | None = None,
) -> float:
	"""Return the approved rate on the date; a rate for the crop wins over one for every crop."""
	work_rate = frappe.qb.DocType("Work Rate")
	query = (
		frappe.qb.from_(work_rate)
		.select(work_rate.rate)
		.where(
			(work_rate.docstatus == 1)
			& (work_rate.company == company)
			& (work_rate.effective_from <= date)
			& (IfNull(work_rate.crop, "").isin([crop or "", ""]))
		)
		.orderby(IfNull(work_rate.crop, ""), order=Order.desc)
		.orderby(work_rate.effective_from, order=Order.desc)
		.limit(1)
	)
	if field_activity:
		query = query.where(work_rate.field_activity == field_activity)
	else:
		query = query.where(work_rate.harvest_uom == harvest_uom)
	result = query.run()
	return result[0][0] if result else 0.0
