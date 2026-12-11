import frappe
from frappe.tests import IntegrationTestCase

from agrims.tests.utils import COMPANY

# The site has its own company and fiscal year; ERPNext test companies would overlap them.
IGNORE_TEST_RECORD_DEPENDENCIES = ["Company", "Employee"]


class TestEstate(IntegrationTestCase):
	def test_estate_name_is_unique(self):
		values = {"doctype": "Estate", "estate_name": "Unique Estate", "company": COMPANY}
		frappe.get_doc(values).insert()
		with self.assertRaises(frappe.DuplicateEntryError):
			frappe.get_doc(values).insert()
