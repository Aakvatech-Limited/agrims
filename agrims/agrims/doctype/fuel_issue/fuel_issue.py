import frappe
from frappe import _
from frappe.model.document import Document

from agrims.dimensions import set_estate_and_field_from_block


class FuelIssue(Document):
	def validate(self):
		set_estate_and_field_from_block(self)
		if not (self.vehicle or self.asset):
			frappe.throw(_("Set the Vehicle or the Machine that took the fuel."))
		if not frappe.get_cached_value("Item", self.item_code, "is_fuel"):
			frappe.throw(_("Item {0} is not marked as fuel.").format(self.item_code))

	def on_submit(self):
		self.db_set("stock_entry", self.make_stock_entry())

	def on_cancel(self):
		if self.stock_entry and frappe.db.get_value("Stock Entry", self.stock_entry, "docstatus") == 1:
			entry = frappe.get_doc("Stock Entry", self.stock_entry)
			# The stock entry belongs to this Fuel Issue; cancelling the issue may cancel it.
			entry.flags.ignore_permissions = True
			entry.cancel()

	def make_stock_entry(self) -> str:
		dimensions = {key: self.get(key) for key in ("estate", "field", "block", "field_activity")}
		entry = frappe.get_doc(
			{
				"doctype": "Stock Entry",
				"stock_entry_type": "Material Issue",
				"company": self.company,
				"posting_date": self.posting_date,
				"set_posting_time": 1,
				"remarks": _("Fuel Issue {0}").format(self.name),
				"items": [
					{
						"item_code": self.item_code,
						"s_warehouse": self.warehouse,
						"qty": self.qty,
						"expense_account": self.expense_account,
						**dimensions,
					}
				],
			}
		)
		# Built only from this submitted Fuel Issue; Crops Managers may have no Stock Entry rights.
		entry.flags.ignore_permissions = True
		entry.insert()
		entry.submit()
		return entry.name
