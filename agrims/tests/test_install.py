import frappe
from frappe.tests import IntegrationTestCase

from agrims import install


class TestInstall(IntegrationTestCase):
	def test_setup_creates_debe_roles_and_dimensions(self):
		install.setup()
		install.setup()

		self.assertTrue(frappe.db.exists("UOM", "Debe"))
		for role in install.ROLES:
			self.assertTrue(frappe.db.exists("Role", role))
		for doctype in install.ACCOUNTING_DIMENSIONS:
			self.assertEqual(frappe.db.count("Accounting Dimension", {"document_type": doctype}), 1)
		for doctype in install.INVENTORY_DIMENSIONS:
			self.assertEqual(frappe.db.count("Inventory Dimension", {"reference_document": doctype}), 1)
