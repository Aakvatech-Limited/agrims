import frappe
from frappe.tests import IntegrationTestCase


class TestNavigation(IntegrationTestCase):
	def test_app_is_on_apps_screen(self):
		apps = frappe.get_hooks("add_to_apps_screen", app_name="agrims")
		self.assertEqual(apps[0]["route"], "/desk/agrims")

	def test_sidebar_groups_master_data_and_settings_closed(self):
		sections = {
			item.label: item.keep_closed
			for item in frappe.get_doc("Sidebar", "Agrims").items
			if item.type == "Section Break"
		}
		self.assertEqual(sections, {"Transactions": 0, "Reports": 0, "Master Data": 1, "Settings": 1})

	def test_workspace_and_dock_exist(self):
		self.assertTrue(frappe.db.exists("Workspace", "Agrims"))
		self.assertEqual(frappe.db.get_value("Dock", "agrims", "app"), "agrims")
