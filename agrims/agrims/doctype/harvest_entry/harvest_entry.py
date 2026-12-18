import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt

from agrims.dimensions import set_estate_and_field_from_block
from agrims.harvest_stock import cancel_harvest_receipt, get_stock_rule, make_harvest_receipt


class HarvestEntry(Document):
	def validate(self):
		set_estate_and_field_from_block(self)
		self.validate_produce_type()
		employees = [row.employee for row in self.workers]
		if len(employees) != len(set(employees)):
			frappe.throw(_("A worker is listed more than once."))
		self.set_totals()

	def on_submit(self):
		self.db_set("approved_by", frappe.session.user)
		rule = get_stock_rule(self.crop, self.produce_type)
		if rule and rule.receive_into_stock_on == "Harvest Entry":
			self.db_set("stock_entry", make_harvest_receipt(self, rule))

	def on_cancel(self):
		cancel_harvest_receipt(self)

	def validate_produce_type(self):
		produce_types = frappe.get_cached_doc("Crop", self.crop).get_produce_types()
		if produce_types and self.produce_type not in produce_types:
			frappe.throw(
				_("Produce Type must be one of {0} for crop {1}.").format(", ".join(produce_types), self.crop)
			)

	def set_totals(self):
		for row in self.workers:
			row.kg = flt(row.quantity) * flt(self.kg_per_harvest_uom)
		self.total_quantity = sum(flt(row.quantity) for row in self.workers)
		self.total_kg = sum(row.kg for row in self.workers)
		self.has_ticket_difference = any(
			row.ticket_quantity and flt(row.ticket_quantity) != flt(row.quantity) for row in self.workers
		)
