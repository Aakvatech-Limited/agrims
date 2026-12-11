import frappe
from frappe.tests import IntegrationTestCase
from frappe.utils import add_months, getdate, today

from agrims.agrims.doctype.block.block import mature_blocks
from agrims.tests.utils import COMPANY, make_block, make_crop, make_crop_variety

# The site has its own company and fiscal year; ERPNext test companies would overlap them.
IGNORE_TEST_RECORD_DEPENDENCIES = ["Company", "Employee", "Cost Center"]


class TestBlock(IntegrationTestCase):
	def test_estate_and_company_come_from_field(self):
		block = make_block("TB-ESTATE")
		self.assertEqual(block.estate, "Test Estate")
		self.assertEqual(block.company, COMPANY)

	def test_variety_of_another_crop_is_rejected(self):
		rice_variety = make_crop_variety("SARO 5", make_crop("Test Rice"))
		with self.assertRaises(frappe.ValidationError):
			make_block("TB-WRONG-VARIETY", crop=make_crop(), crop_variety=rice_variety)

	def test_event_variety_must_match_event_crop(self):
		coffee_variety = make_crop_variety("SL 28", make_crop())
		block = make_block("TB-EVENT")
		block.append(
			"block_events",
			{
				"event_date": "2026-12-01",
				"event_type": "Crop Change",
				"crop": make_crop("Test Rice"),
				"crop_variety": coffee_variety,
			},
		)
		with self.assertRaises(frappe.ValidationError):
			block.save()

	def test_replanting_to_a_new_crop_is_recorded(self):
		rice_variety = make_crop_variety("SARO 5", make_crop("Test Rice"))
		block = make_block("TB-REPLANT")
		block.append(
			"block_events",
			{
				"event_date": "2026-12-01",
				"event_type": "Crop Change",
				"crop": "Test Rice",
				"crop_variety": rice_variety,
			},
		)
		block.crop, block.crop_variety = "Test Rice", rice_variety
		block.save()
		self.assertEqual(block.block_events[0].crop, "Test Rice")

	def test_maturity_date_follows_crop_immature_period(self):
		frappe.db.set_value("Crop", make_crop("Test Tea"), "immature_period_months", 36)
		block = make_block("TB-MATURITY", crop="Test Tea", planting_date="2026-01-15", status="Immature")
		self.assertEqual(getdate(block.maturity_date), getdate("2029-01-15"))
		self.assertEqual(block.status, "Immature")

	def test_block_past_maturity_turns_mature(self):
		frappe.db.set_value("Crop", make_crop("Test Tea"), "immature_period_months", 36)
		block = make_block("TB-MATURE", crop="Test Tea", planting_date="2026-01-15", status="Immature")
		frappe.db.set_value("Block", block.name, "maturity_date", add_months(today(), -1))
		mature_blocks()
		self.assertEqual(frappe.db.get_value("Block", block.name, "status"), "Mature")
