import frappe
from frappe.tests import IntegrationTestCase

from agrims.tests.utils import COMPANY, make_employee

# The site has its own company and fiscal year; ERPNext test companies would overlap them.
IGNORE_TEST_RECORD_DEPENDENCIES = ["Company", "Employee"]


class TestCrew(IntegrationTestCase):
	def test_member_listed_twice_is_rejected(self):
		employee = make_employee("Juma")
		crew = frappe.get_doc(
			{
				"doctype": "Crew",
				"crew_name": "Test Crew Twice",
				"company": COMPANY,
				"supervisor": employee,
				"members": [{"employee": employee}, {"employee": employee}],
			}
		)
		with self.assertRaises(frappe.ValidationError):
			crew.insert()
