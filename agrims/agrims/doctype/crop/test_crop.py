import frappe
from frappe.tests import IntegrationTestCase
from frappe.utils import getdate

from agrims.tests.utils import make_crop, make_staged_crop

# Debe is created by agrims setup; ERPNext UOM test records would pull in test companies.
IGNORE_TEST_RECORD_DEPENDENCIES = ["UOM", "Company", "Item", "Warehouse", "Quality Inspection Template"]


class TestCrop(IntegrationTestCase):
	def test_harvest_uom_defaults_to_debe(self):
		self.assertEqual(frappe.db.get_value("Crop", make_crop(), "harvest_uom"), "Debe")

	def test_crop_year_follows_start_month(self):
		crop = make_staged_crop("Test Year Coffee", ("Cherry", "Parchment"), start_month=7)
		self.assertEqual(
			(crop.get_crop_year("2026-06-30"), crop.get_crop_year("2026-07-01")), ("2025-2026", "2026-2027")
		)
		self.assertEqual(
			crop.get_crop_year_dates("2026-2027"), (getdate("2026-07-01"), getdate("2027-06-30"))
		)
		with self.assertRaises(frappe.ValidationError):
			crop.get_crop_year_dates("26/27")

	def test_stage_can_appear_once(self):
		with self.assertRaises(frappe.ValidationError):
			make_staged_crop("Test Twice Coffee", ("Cherry", "Cherry"))
