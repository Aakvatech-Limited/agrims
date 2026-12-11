import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt, today

from agrims.costing import get_expenses


class NurseryBatch(Document):
	def validate(self):
		self.validate_stages()
		last = self.stages[-1] if self.stages else None
		self.current_stage = last.nursery_stage if last else None
		self.seedlings_alive = last.alive_count if last else self.seeds_sown
		before = self.get_doc_before_save()
		if before and before.status != "In Progress" and before.seedlings_alive != self.seedlings_alive:
			frappe.throw(_("Seedlings are already raised; the alive count cannot change."))
		if not frappe.get_cached_value("Item", self.seedling_item, "has_batch_no"):
			frappe.throw(_("Seedling item {0} must have batch numbers.").format(self.seedling_item))

	def validate_stages(self):
		crop_stages = frappe.get_cached_doc("Crop", self.crop).get_nursery_stages()
		previous_index, previous_alive = -1, self.seeds_sown
		for row in self.stages:
			if row.nursery_stage not in crop_stages:
				frappe.throw(
					_("Row {0}: {1} is not a nursery stage of {2}.").format(
						row.idx, row.nursery_stage, self.crop
					)
				)
			index = crop_stages.index(row.nursery_stage)
			if index < previous_index:
				frappe.throw(_("Row {0}: stages must follow the crop's nursery order.").format(row.idx))
			if row.alive_count > previous_alive:
				frappe.throw(_("Row {0}: Alive cannot be more than the row before.").format(row.idx))
			previous_index, previous_alive = index, row.alive_count

	@property
	def is_at_final_stage(self) -> bool:
		stages = frappe.get_cached_doc("Crop", self.crop).get_nursery_stages()
		return bool(stages) and self.current_stage == stages[-1]

	@frappe.whitelist()
	def raise_seedlings(self):
		"""Receive the surviving seedlings into stock at the nursery cost per seedling."""
		self.check_permission("write")
		if self.status != "In Progress" or not self.is_at_final_stage or not self.seedlings_alive:
			frappe.throw(
				_("Seedlings can be raised once, after the last nursery stage, when some are alive.")
			)
		cost = flt(get_expenses(self.company, self.start_date, today(), nursery_batch=self.name)[0].cost)
		self.nursery_cost = cost
		self.cost_per_seedling = cost / self.seedlings_alive
		self.batch_no = self.make_batch()
		self.receipt = self.make_stock_entry(
			"Material Receipt",
			{
				"t_warehouse": self.nursery_warehouse,
				"basic_rate": self.cost_per_seedling,
				"set_basic_rate_manually": 1,
			},
			self.seedlings_alive,
			self.cost_account,
			nursery_batch=self.name,
		)
		self.status = "Raised"
		self.save()

	@frappe.whitelist()
	def issue_seedlings(self, block: str, qty: int, purpose: str) -> str:
		"""Issue raised seedlings to a block for planting or gap filling."""
		self.check_permission("write")
		if self.status != "Raised":
			frappe.throw(_("Raise the seedlings before issuing them."))
		if purpose not in ("Planting", "Gap Filling"):
			frappe.throw(_("Purpose must be Planting or Gap Filling."))
		return self.make_stock_entry(
			"Material Issue",
			{"s_warehouse": self.nursery_warehouse},
			qty,
			self.planting_account,
			block=block,
			remarks=_("{0} from Nursery Batch {1}").format(_(purpose), self.name),
		)

	def make_batch(self) -> str:
		batch = frappe.get_doc({"doctype": "Batch", "batch_id": self.name, "item": self.seedling_item})
		# Created only by this Nursery Batch after its write check; Crops users may have no Batch rights.
		batch.flags.ignore_permissions = True
		batch.insert()
		return batch.name

	def make_stock_entry(self, purpose: str, row: dict, qty, account: str, remarks=None, **dimensions) -> str:
		entry = frappe.get_doc(
			{
				"doctype": "Stock Entry",
				"stock_entry_type": purpose,
				"company": self.company,
				"remarks": remarks or _("Nursery Batch {0}").format(self.name),
				"items": [
					{
						**row,
						**dimensions,
						"item_code": self.seedling_item,
						"qty": qty,
						"batch_no": self.batch_no,
						"use_serial_batch_fields": 1,
						"expense_account": account,
					}
				],
			}
		)
		# Built only from this Nursery Batch after its write check; Crops users may have no Stock Entry rights.
		entry.flags.ignore_permissions = True
		entry.insert()
		entry.submit()
		return entry.name


@frappe.whitelist()
@frappe.validate_and_sanitize_search_inputs
def get_crop_nursery_stages(
	doctype: str, txt: str, searchfield: str, start: int, page_len: int, filters: dict
) -> list:
	"""Nursery stages of the crop, in crop order."""
	crop = filters.get("crop")
	if not crop:
		return []
	frappe.has_permission("Crop", doc=crop, throw=True)
	stages = frappe.get_cached_doc("Crop", crop).get_nursery_stages()
	return [[stage] for stage in stages if txt.lower() in stage.lower()][start : start + page_len]
