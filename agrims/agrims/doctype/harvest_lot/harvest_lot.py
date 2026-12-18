import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt, getdate

from agrims.dimensions import set_estate_and_field_from_block
from agrims.harvest_stock import cancel_harvest_receipt, get_stock_rule, make_harvest_receipt


class HarvestLot(Document):
	def validate(self):
		set_estate_and_field_from_block(self)
		self.validate_stock_rule()
		names = [row.harvest_entry for row in self.entries]
		if len(names) != len(set(names)):
			frappe.throw(_("A Harvest Entry is listed more than once."))
		self.set_entry_totals()
		self.validate_entries_not_in_other_lot(names)

	def on_submit(self):
		self.db_set("stock_entry", make_harvest_receipt(self, self.validate_stock_rule()))

	def on_cancel(self):
		cancel_harvest_receipt(self)

	def validate_stock_rule(self):
		rule = get_stock_rule(self.crop, self.produce_type)
		if not rule or rule.receive_into_stock_on != "Harvest Lot":
			frappe.throw(
				_("Set Receive into Stock On to Harvest Lot for produce type {0} of crop {1} first.").format(
					self.produce_type or _("(none)"), self.crop
				)
			)
		return rule

	def set_entry_totals(self):
		self.harvest_uom = None
		for row in self.entries:
			self.set_entry_details(row)
		self.total_quantity = sum(flt(row.quantity) for row in self.entries)
		self.total_kg = sum(flt(row.kg) for row in self.entries)

	def set_entry_details(self, row):
		entry = frappe.db.get_value(
			"Harvest Entry",
			row.harvest_entry,
			[
				"docstatus",
				"block",
				"produce_type",
				"harvest_date",
				"harvest_uom",
				"total_quantity",
				"total_kg",
			],
			as_dict=True,
		)
		if not entry or entry.docstatus != 1:
			frappe.throw(_("Row {0}: submit Harvest Entry {1} first.").format(row.idx, row.harvest_entry))
		if (entry.block, entry.produce_type or None, getdate(entry.harvest_date)) != (
			self.block,
			self.produce_type or None,
			getdate(self.lot_date),
		):
			frappe.throw(
				_(
					"Row {0}: Harvest Entry {1} must have the same block, produce type and date as the lot."
				).format(row.idx, row.harvest_entry)
			)
		if self.harvest_uom and entry.harvest_uom != self.harvest_uom:
			frappe.throw(_("Row {0}: all Harvest Entries must use the same Harvest UOM.").format(row.idx))
		self.harvest_uom = entry.harvest_uom
		row.harvest_date, row.quantity, row.kg = entry.harvest_date, entry.total_quantity, entry.total_kg

	def validate_entries_not_in_other_lot(self, names: list):
		taken = self.get_entries_in_other_lots(names)
		if taken:
			frappe.throw(_("Harvest Entry {0} is already in Harvest Lot {1}.").format(*taken[0]))

	def get_entries_in_other_lots(self, names: list) -> list:
		if not names:
			return []
		lot, row = frappe.qb.DocType("Harvest Lot"), frappe.qb.DocType("Harvest Lot Entry")
		return (
			frappe.qb.from_(row)
			.join(lot)
			.on(lot.name == row.parent)
			.select(row.harvest_entry, lot.name)
			.where(row.harvest_entry.isin(names) & (lot.docstatus < 2) & (lot.name != self.name))
			.run()
		)

	@frappe.whitelist(methods=["POST"])
	def set_harvest_entries(self):
		"""Fill the lot with the submitted Harvest Entries of its date, block and produce type."""
		names = frappe.get_list(
			"Harvest Entry",
			filters={
				"docstatus": 1,
				"block": self.block,
				"harvest_date": self.lot_date,
				"produce_type": self.produce_type or ("is", "not set"),
			},
			pluck="name",
			order_by="name",
		)
		taken = {name for name, _lot in self.get_entries_in_other_lots(names)}
		self.set("entries", [{"harvest_entry": name} for name in names if name not in taken])
		self.set_entry_totals()

	@frappe.whitelist(methods=["POST"])
	def make_quality_inspection(self) -> str:
		"""Draft a Quality Inspection of the lot's stock receipt, with the produce type's template."""
		self.check_permission("write")
		frappe.has_permission("Quality Inspection", "create", throw=True)
		if self.docstatus != 1 or not self.stock_entry:
			frappe.throw(_("Submit the Harvest Lot before its quality inspection."))
		if self.quality_inspection:
			frappe.throw(
				_("Harvest Lot {0} already has Quality Inspection {1}.").format(
					self.name, self.quality_inspection
				)
			)
		draft = frappe.db.get_value(
			"Quality Inspection",
			{"reference_type": "Stock Entry", "reference_name": self.stock_entry, "docstatus": 0},
		)
		if draft:
			return draft
		rule = self.validate_stock_rule()
		sample_kg = sum(flt(row.kg) for row in self.samples if row.purpose == "Quality Inspection")
		inspection = frappe.get_doc(
			{
				"doctype": "Quality Inspection",
				"inspection_type": "Incoming",
				"reference_type": "Stock Entry",
				"reference_name": self.stock_entry,
				"item_code": rule.item,
				"sample_size": sample_kg or 1,
				"inspected_by": frappe.session.user,
				"quality_inspection_template": rule.quality_inspection_template,
				"remarks": f"{_('Harvest Lot')} {self.name}",
			}
		)
		inspection.get_item_specification_details()
		return inspection.insert().name
