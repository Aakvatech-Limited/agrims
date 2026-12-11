import frappe
from frappe.model.workflow import apply_workflow
from frappe.tests import IntegrationTestCase

from agrims.api.capture import get_masters, sync
from agrims.tests.utils import make_block, make_employee


def harvest_change(client_id: str, employee: str, quantity: float = 2) -> dict:
	return {
		"client_id": client_id,
		"doctype": "Harvest Entry",
		"doc": {
			"harvest_date": "2026-12-10",
			"block": "TB-01",
			"workers": [{"employee": employee, "quantity": quantity}],
			"latitude": -3.37,
			"longitude": 36.68,
			"docstatus": 1,
		},
	}


class TestCapture(IntegrationTestCase):
	def setUp(self):
		make_block()

	def test_sync_saves_draft_once_and_updates_on_resend(self):
		picker = make_employee("Capture")
		client_id = frappe.generate_hash()
		[result] = sync([harvest_change(client_id, picker)])
		self.assertEqual(result["status"], "saved")
		harvest = frappe.get_doc("Harvest Entry", result["name"])
		self.assertEqual((harvest.docstatus, harvest.total_quantity, harvest.latitude), (0, 2, -3.37))

		[again] = sync([harvest_change(client_id, picker, quantity=5)])
		self.assertEqual(again["name"], result["name"])
		self.assertEqual(frappe.db.get_value("Harvest Entry", result["name"], "total_quantity"), 5)

	def test_resend_after_approval_is_a_conflict(self):
		picker = make_employee("Conflict")
		client_id = frappe.generate_hash()
		[result] = sync([harvest_change(client_id, picker)])
		harvest = frappe.get_doc("Harvest Entry", result["name"])
		apply_workflow(apply_workflow(harvest, "Submit for Approval"), "Approve")

		[again] = sync([harvest_change(client_id, picker, quantity=9)])
		self.assertEqual(again["status"], "conflict")
		self.assertEqual(frappe.db.get_value("Harvest Entry", result["name"], "total_quantity"), 2)

	def test_invalid_change_returns_error_and_keeps_others(self):
		picker = make_employee("Mixed")
		bad = harvest_change(frappe.generate_hash(), picker)
		bad["doc"]["block"] = "NO-SUCH-BLOCK"
		results = sync([bad, harvest_change(frappe.generate_hash(), picker)])
		self.assertEqual([r["status"] for r in results], ["error", "saved"])

	def test_change_cannot_take_rows_from_another_document(self):
		picker = make_employee("Rows")
		[first] = sync([harvest_change(frappe.generate_hash(), picker)])
		row = frappe.get_doc("Harvest Entry", first["name"]).workers[0]
		change = harvest_change(frappe.generate_hash(), picker)
		change["doc"]["doctype"] = "Crop"
		change["doc"]["workers"][0].update({"name": row.name, "parent": first["name"]})
		[second] = sync([change])
		self.assertEqual(second["status"], "saved")
		self.assertEqual(frappe.db.get_value("Harvest Entry Worker", row.name, "parent"), first["name"])
		self.assertTrue(second["name"].startswith("AGR-HE-"))

	def test_masters_list_blocks_and_produce_types(self):
		masters = get_masters()
		self.assertIn("TB-01", [b.name for b in masters["blocks"]])
		self.assertIn("Test Coffee", [c.name for c in masters["crops"]])
