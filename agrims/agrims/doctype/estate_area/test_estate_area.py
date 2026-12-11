import frappe
from frappe.tests import IntegrationTestCase

from agrims.tests.utils import make_block

# The site has its own company and fiscal year; ERPNext test companies would overlap them.
IGNORE_TEST_RECORD_DEPENDENCIES = ["Company", "Employee", "Cost Center"]


class TestEstateArea(IntegrationTestCase):
	def test_cost_center_of_another_company_is_rejected(self):
		make_block()
		other_cost_center = frappe.db.get_value("Cost Center", {"company": ("!=", "Agrims Test Estates")})
		if not other_cost_center:
			self.skipTest("No cost center of another company on this site")
		area = frappe.get_doc(
			{
				"doctype": "Estate Area",
				"area_name": "Mill",
				"estate": "Test Estate",
				"area_type": "Processing Plant",
				"cost_center": other_cost_center,
			}
		)
		with self.assertRaises(frappe.ValidationError):
			area.insert()

	def test_company_comes_from_estate(self):
		make_block()
		area = frappe.get_doc(
			{
				"doctype": "Estate Area",
				"area_name": "Nursery",
				"estate": "Test Estate",
				"area_type": "Nursery",
			}
		).insert()
		self.assertEqual(area.company, "Agrims Test Estates")
