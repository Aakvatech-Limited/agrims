from frappe.tests import IntegrationTestCase

from agrims.tests.utils import COMPANY, make_block

# The site has its own company and fiscal year; ERPNext test companies would overlap them.
IGNORE_TEST_RECORD_DEPENDENCIES = ["Company", "Employee"]


class TestField(IntegrationTestCase):
	def test_company_comes_from_estate(self):
		block = make_block()
		self.assertEqual(block.company, COMPANY)
