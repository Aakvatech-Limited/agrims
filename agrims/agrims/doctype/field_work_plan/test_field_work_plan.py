import frappe
from frappe.tests import IntegrationTestCase

from agrims.tests.utils import COMPANY, make_block, make_crop

# The site has its own company and fiscal year; ERPNext test companies would overlap them.
IGNORE_TEST_RECORD_DEPENDENCIES = ["Company", "Item", "UOM", "User"]


def make_activity(name: str, crop: str | None = None) -> str:
	if not frappe.db.exists("Field Activity", name):
		frappe.get_doc(
			{
				"doctype": "Field Activity",
				"activity_name": name,
				"uom": "Debe",
				"rate_type": "Task",
				"crops": [{"crop": crop}] if crop else [],
			}
		).insert()
	return name


def make_plan(activity: str, block: str = "TB-01", planned_date: str = "2026-12-05"):
	return frappe.get_doc(
		{
			"doctype": "Field Work Plan",
			"company": COMPANY,
			"estate": "Test Estate",
			"from_date": "2026-12-01",
			"to_date": "2026-12-31",
			"activities": [
				{
					"block": block,
					"field_activity": activity,
					"planned_quantity": 10,
					"planned_date": planned_date,
				}
			],
		}
	)


class TestFieldWorkPlan(IntegrationTestCase):
	def setUp(self):
		make_block()

	def test_submit_records_approver(self):
		plan = make_plan(make_activity("Test Slashing")).insert()
		plan.submit()
		self.assertEqual(plan.approved_by, frappe.session.user)
		self.assertEqual(plan.activities[0].uom, "Debe")

	def test_activity_of_another_crop_is_rejected(self):
		activity = make_activity("Test Rice Transplanting", make_crop("Test Rice"))
		with self.assertRaises(frappe.ValidationError):
			make_plan(activity).insert()

	def test_planned_date_outside_period_is_rejected(self):
		with self.assertRaises(frappe.ValidationError):
			make_plan(make_activity("Test Slashing"), planned_date="2027-01-05").insert()

	def test_block_of_another_estate_is_rejected(self):
		if not frappe.db.exists("Estate", "Other Test Estate"):
			frappe.get_doc(
				{"doctype": "Estate", "estate_name": "Other Test Estate", "company": COMPANY}
			).insert()
			frappe.get_doc(
				{"doctype": "Field", "field_code": "OTF-01", "estate": "Other Test Estate"}
			).insert()
		frappe.get_doc(
			{"doctype": "Block", "block_code": "OTB-01", "field": "OTF-01", "crop": make_crop()}
		).insert()
		with self.assertRaises(frappe.ValidationError):
			make_plan(make_activity("Test Slashing"), block="OTB-01").insert()

	def test_activity_for_another_stage_is_rejected(self):
		activity = frappe.get_doc(
			{
				"doctype": "Field Activity",
				"activity_name": "Test Mature Picking",
				"uom": "Debe",
				"rate_type": "Piece",
				"crops": [{"crop": make_crop(), "crop_stage": "Mature"}],
			}
		).insert()
		make_block("TB-YOUNG", status="Immature")
		make_block("TB-OLD", status="Mature")
		with self.assertRaises(frappe.ValidationError):
			make_plan(activity.name, block="TB-YOUNG").insert()
		make_plan(activity.name, block="TB-OLD").insert()
