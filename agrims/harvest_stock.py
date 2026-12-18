import frappe
from frappe import _
from frappe.utils import flt

STOCK_UOM = "Kg"


def get_stock_rule(crop: str, produce_type: str | None):
	"""The Crop Produce Types row that says how this harvested crop is received into stock."""
	row = frappe.get_cached_doc("Crop", crop).get_produce_type(produce_type)
	return row if row and row.receive_into_stock_on != "None" else None


def make_harvest_receipt(doc, rule) -> str:
	"""Receive the kg of a Harvest Entry or Harvest Lot into the warehouse of its produce type."""
	kg = flt(doc.weighed_kg) or flt(doc.total_kg)
	if kg <= 0:
		frappe.throw(_("Set the quantity before receiving {0} into stock.").format(doc.name))
	entry = frappe.get_doc(
		{
			"doctype": "Stock Entry",
			"stock_entry_type": "Material Receipt",
			"company": doc.company,
			"posting_date": doc.get("harvest_date") or doc.get("lot_date"),
			"set_posting_time": 1,
			"remarks": f"{_(doc.doctype)} {doc.name}",
			"items": [
				{
					"item_code": rule.item,
					"t_warehouse": rule.warehouse,
					"qty": kg,
					"uom": STOCK_UOM,
					"allow_zero_valuation_rate": 1,
					**{key: doc.get(key) for key in ("estate", "field", "block")},
				}
			],
		}
	)
	# Built only from the submitted harvest document; Crops Managers may have no Stock Entry rights.
	entry.flags.ignore_permissions = True
	entry.insert()
	entry.submit()
	return entry.name


def cancel_harvest_receipt(doc):
	if doc.stock_entry and frappe.db.get_value("Stock Entry", doc.stock_entry, "docstatus") == 1:
		entry = frappe.get_doc("Stock Entry", doc.stock_entry)
		# The stock entry belongs to this harvest document; cancelling it may cancel the entry.
		entry.flags.ignore_permissions = True
		entry.cancel()
