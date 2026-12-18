import frappe
from frappe.tests import IntegrationTestCase

from agrims.agrims.doctype.harvest_entry.test_harvest_entry import make_harvest
from agrims.tests.test_procurement import get_warehouse, make_stock_item
from agrims.tests.utils import make_block, make_crop, make_employee

IGNORE_TEST_RECORD_DEPENDENCIES = [
	"Company",
	"Employee",
	"UOM",
	"User",
	"Warehouse",
	"Item",
	"Stock Entry",
	"Quality Inspection",
	"Quality Inspection Template",
]


def make_stock_crop(crop_name: str = "Test Stock Coffee") -> str:
	"""A crop where Cherry is received by Harvest Lot, Mbuni by Harvest Entry and Pulp not at all."""
	item = make_stock_item("Test Harvested Coffee", stock_uom="Kg")
	crop = frappe.get_doc("Crop", make_crop(crop_name))
	stock = {"item": item, "warehouse": get_warehouse()}
	crop.set(
		"produce_types",
		[
			{"produce_type": "Cherry", "receive_into_stock_on": "Harvest Lot", **stock},
			{"produce_type": "Mbuni", "receive_into_stock_on": "Harvest Entry", **stock},
			{"produce_type": "Pulp", "receive_into_stock_on": "None"},
		],
	)
	crop.save()
	make_block("TB-STOCK", crop=crop.name)
	return crop.name


def submit_harvest(produce_type: str, quantity: float, **values):
	harvest = make_harvest(
		[{"employee": make_employee(produce_type), "quantity": quantity}],
		block="TB-STOCK",
		produce_type=produce_type,
		**values,
	).insert()
	return harvest.submit()


def make_lot(entries: list, **values):
	lot = {"doctype": "Harvest Lot", "lot_date": "2026-12-10", "block": "TB-STOCK", "produce_type": "Cherry"}
	return frappe.get_doc({**lot, "entries": [{"harvest_entry": entry.name} for entry in entries], **values})


def get_received_qty(stock_entry: str) -> float:
	return frappe.db.get_value("Stock Entry Detail", {"parent": stock_entry}, "transfer_qty")


class TestHarvestLot(IntegrationTestCase):
	def setUp(self):
		make_stock_crop()

	def test_crop_needs_item_and_warehouse_to_receive(self):
		crop = frappe.get_doc("Crop", make_crop("Test Stock Rule Crop"))
		crop.set("produce_types", [{"produce_type": "Cherry", "receive_into_stock_on": "Harvest Lot"}])
		with self.assertRaises(frappe.ValidationError):
			crop.save()

	def test_harvest_entry_receives_only_its_own_produce_type(self):
		mbuni = submit_harvest("Mbuni", 2)
		self.assertEqual(get_received_qty(mbuni.stock_entry), 36)
		self.assertIsNone(submit_harvest("Cherry", 2).stock_entry)
		self.assertIsNone(submit_harvest("Pulp", 2).stock_entry)
		mbuni.cancel()
		self.assertEqual(frappe.db.get_value("Stock Entry", mbuni.stock_entry, "docstatus"), 2)

	def test_lot_receives_its_entries_once(self):
		day = {"harvest_date": "2026-12-14"}
		first, second = submit_harvest("Cherry", 2, **day), submit_harvest("Cherry", 3, **day)
		lot = make_lot([], lot_date="2026-12-14")
		lot.set_harvest_entries()
		self.assertEqual({row.harvest_entry for row in lot.entries}, {first.name, second.name})
		self.assertEqual((lot.total_quantity, lot.total_kg, lot.harvest_uom), (5, 90, "Debe"))
		lot.weighed_kg = 88
		lot.insert().submit()
		self.assertEqual(get_received_qty(lot.stock_entry), 88)
		with self.assertRaises(frappe.ValidationError):
			make_lot([first], lot_date="2026-12-14").insert()
		lot.cancel()
		self.assertEqual(frappe.db.get_value("Stock Entry", lot.stock_entry, "docstatus"), 2)

	def test_lot_rejects_entries_of_other_produce_type_or_day(self):
		with self.assertRaises(frappe.ValidationError):
			make_lot([submit_harvest("Cherry", 1, harvest_date="2026-12-09")]).insert()
		with self.assertRaises(frappe.ValidationError):
			make_lot([submit_harvest("Mbuni", 1)], produce_type="Mbuni").insert()

	def test_lot_needs_submitted_entries(self):
		draft = make_harvest(
			[{"employee": make_employee("Draft"), "quantity": 1}], block="TB-STOCK", produce_type="Cherry"
		).insert()
		with self.assertRaises(frappe.ValidationError):
			make_lot([draft]).insert()

	def test_quality_inspection_of_lot(self):
		day = {"harvest_date": "2026-12-15"}
		lot = make_lot([submit_harvest("Cherry", 2, **day)], lot_date="2026-12-15")
		lot.append("samples", {"kg": 2, "purpose": "Quality Inspection"})
		lot.insert().submit()
		name = lot.make_quality_inspection()
		self.assertEqual(lot.make_quality_inspection(), name)
		inspection = frappe.get_doc("Quality Inspection", name)
		self.assertEqual((inspection.reference_name, inspection.sample_size), (lot.stock_entry, 2))
		inspection.submit()
		lot.reload()
		self.assertEqual((lot.quality_inspection, lot.quality_status), (name, "Accepted"))
		lot.cancel()
		inspection.reload().cancel()
		self.assertEqual(frappe.db.get_value("Stock Entry", lot.stock_entry, "docstatus"), 2)

	def test_quality_inspection_needs_submitted_lot(self):
		lot = make_lot(
			[submit_harvest("Cherry", 1, harvest_date="2026-12-16")], lot_date="2026-12-16"
		).insert()
		with self.assertRaises(frappe.ValidationError):
			lot.make_quality_inspection()
