import frappe
from frappe.tests import IntegrationTestCase

from agrims.tests.utils import make_crop

# Debe is created by agrims setup; ERPNext UOM test records would pull in test companies.
IGNORE_TEST_RECORD_DEPENDENCIES = ["UOM"]


def make_activity(name: str, crops: list[dict] | None = None):
	return frappe.get_doc(
		{
			"doctype": "Field Activity",
			"activity_name": name,
			"uom": "Debe",
			"rate_type": "Piece",
			"crops": crops or [],
		}
	)


class TestFieldActivity(IntegrationTestCase):
	def test_activity_without_crops_applies_to_every_crop(self):
		self.assertTrue(make_activity("Test Weeding").is_applicable(make_crop("Test Rice")))

	def test_activity_applies_only_to_listed_crop_and_stage(self):
		activity = make_activity(
			"Test Pruning", [{"crop": make_crop(), "crop_stage": "Mature"}, {"crop": make_crop("Test Tea")}]
		)
		self.assertTrue(activity.is_applicable("Test Coffee", "Mature"))
		self.assertFalse(activity.is_applicable("Test Coffee", "Nursery"))
		self.assertTrue(activity.is_applicable("Test Tea", "Nursery"))
		self.assertFalse(activity.is_applicable(make_crop("Test Rice")))

	def test_repeated_crop_and_stage_is_rejected(self):
		crop = make_crop()
		activity = make_activity("Test Spraying", [{"crop": crop}, {"crop": crop}])
		with self.assertRaises(frappe.ValidationError):
			activity.insert()
