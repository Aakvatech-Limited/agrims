from unittest.mock import patch

import frappe
from frappe.tests import IntegrationTestCase

from agrims.agrims.report.cost_per_kg.test_cost_per_kg import make_cocoa_year
from agrims.dashboard import DASHBOARDS, get_dashboard
from agrims.tests.utils import COMPANY

FILTERS = {"company": COMPANY, "from_date": "2028-01-01", "to_date": "2028-12-31"}


def get_cards(dashboard: str, **filters) -> dict:
	return {card["key"]: card["value"] for card in get_dashboard(dashboard, {**FILTERS, **filters})["cards"]}


def make_crops_user() -> str:
	email = "agrims-dashboard-user@example.com"
	if not frappe.db.exists("User", email):
		user = frappe.get_doc(
			{"doctype": "User", "email": email, "first_name": "Dashboard", "send_welcome_email": 0}
		)
		user.append("roles", {"role": "Crops User"})
		user.insert(ignore_permissions=True)
	return email


def extra_cards(dashboard, filters):
	return {"cards": [{"key": "lots", "label": "Lots", "fieldtype": "Int", "value": 3}]}


class TestDashboard(IntegrationTestCase):
	def setUp(self):
		make_cocoa_year()

	def tearDown(self):
		frappe.set_user("Administrator")

	def test_every_dashboard_renders(self):
		for dashboard in DASHBOARDS:
			result = get_dashboard(dashboard, FILTERS)
			self.assertTrue(result["cards"], dashboard)
			self.assertTrue(result["charts"], dashboard)

	def test_crop_filter_limits_cards(self):
		self.assertGreaterEqual(get_cards("Sales/Export", crop="Test Cocoa")["harvest_kg"], 100)
		self.assertEqual(get_cards("Sales/Export", crop="Test Coffee")["harvest_kg"], 0)

	def test_cost_cards_need_ledger_access(self):
		frappe.set_user(make_crops_user())
		cards = get_cards("Finance")
		self.assertNotIn("total_cost", cards)
		self.assertIn("immature_area", cards)

	def test_cost_cards_follow_company_user_permission(self):
		other_company = {"Company": [{"doc": "Another Company"}]}
		with patch("agrims.dashboard.get_user_permissions", return_value=other_company):
			cards = get_cards("Finance")
		self.assertNotIn("total_cost", cards)
		self.assertIn("immature_area", cards)

	def test_cost_cards_need_a_permitted_estate_filter(self):
		one_estate = {"Estate": [{"doc": "Test Estate"}]}
		with patch("agrims.dashboard.get_user_permissions", return_value=one_estate):
			self.assertNotIn("total_cost", get_cards("Finance"))
			self.assertNotIn("total_cost", get_cards("Finance", estate="Other Estate"))
			self.assertIn("total_cost", get_cards("Finance", estate="Test Estate"))

	def test_unknown_dashboard_is_rejected(self):
		with self.assertRaises(frappe.ValidationError):
			get_dashboard("Unknown", FILTERS)

	def test_crop_apps_add_cards_by_hook(self):
		get_hooks = frappe.get_hooks

		def with_extra_cards(hook=None, *args, **kwargs):
			if hook == "agrims_dashboard":
				return ["agrims.tests.test_dashboard.extra_cards"]
			return get_hooks(hook, *args, **kwargs)

		with patch("frappe.get_hooks", side_effect=with_extra_cards):
			self.assertEqual(get_cards("QC")["lots"], 3)
