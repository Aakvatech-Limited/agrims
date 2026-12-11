import frappe
from frappe.tests import IntegrationTestCase

from agrims.tests.utils import make_crop

# Debe is created by agrims setup; ERPNext UOM test records would pull in test companies.
IGNORE_TEST_RECORD_DEPENDENCIES = ["UOM"]


class TestCrop(IntegrationTestCase):
	def test_harvest_uom_defaults_to_debe(self):
		self.assertEqual(frappe.db.get_value("Crop", make_crop(), "harvest_uom"), "Debe")
