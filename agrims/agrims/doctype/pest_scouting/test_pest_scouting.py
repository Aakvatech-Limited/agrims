import frappe
from frappe.tests import IntegrationTestCase

from agrims.agrims.doctype.pest_disease.pest_disease import get_pest_diseases_for_crop
from agrims.tests.utils import make_block, make_crop

IGNORE_TEST_RECORD_DEPENDENCIES = ["Company", "Employee", "UOM"]


def make_pest(name: str, crop: str | None = None, category: str = "Pest") -> str:
	if not frappe.db.exists("Pest Disease", name):
		frappe.get_doc(
			{
				"doctype": "Pest Disease",
				"pest_disease_name": name,
				"category": category,
				"crops": [{"crop": crop}] if crop else [],
			}
		).insert()
	return name


def make_scouting(pest: str):
	return frappe.get_doc(
		{
			"doctype": "Pest Scouting",
			"block": "TB-01",
			"observations": [{"pest_disease": pest, "damage_percent": 12}],
		}
	)


class TestPestScouting(IntegrationTestCase):
	def setUp(self):
		make_block()

	def test_pest_of_the_crop_is_accepted(self):
		scouting = make_scouting(make_pest("Test Berry Borer", make_crop())).insert()
		self.assertEqual((scouting.crop, scouting.estate), ("Test Coffee", "Test Estate"))
		self.assertEqual(scouting.observations[0].category, "Pest")

	def test_pest_of_another_crop_is_rejected(self):
		with self.assertRaises(frappe.ValidationError):
			make_scouting(make_pest("Test Rice Blast", make_crop("Test Rice"), "Disease")).insert()

	def test_search_lists_crop_and_general_pests_only(self):
		make_pest("Test Berry Borer", make_crop())
		make_pest("Test Rice Blast", make_crop("Test Rice"), "Disease")
		make_pest("Test Ladybird", category="Predator")
		names = [
			row[0]
			for row in get_pest_diseases_for_crop(
				"Pest Disease", "Test", "name", 0, 50, {"crop": "Test Coffee"}
			)
		]
		self.assertIn("Test Berry Borer", names)
		self.assertIn("Test Ladybird", names)
		self.assertNotIn("Test Rice Blast", names)
