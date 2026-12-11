import frappe
from frappe.tests import IntegrationTestCase

from agrims.tests.utils import COMPANY


def make_employee(first_name: str, last_name: str):
	return frappe.get_doc(
		{
			"doctype": "Employee",
			"first_name": first_name,
			"last_name": last_name,
			"gender": "Female",
			"date_of_birth": "1990-05-04",
			"date_of_joining": "2026-01-01",
			"company": COMPANY,
			"employment_type": "Casual",
		}
	)


class TestEmployee(IntegrationTestCase):
	def test_same_name_and_birth_date_is_rejected(self):
		last_name = frappe.generate_hash(length=8)
		make_employee("Neema", last_name).insert()
		with self.assertRaises(frappe.ValidationError):
			make_employee("Neema", last_name).insert()

	def test_other_name_is_allowed(self):
		last_name = frappe.generate_hash(length=8)
		make_employee("Neema", last_name).insert()
		make_employee("Rehema", last_name).insert()
