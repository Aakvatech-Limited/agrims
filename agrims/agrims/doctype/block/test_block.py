import frappe
from frappe.tests import IntegrationTestCase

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
