import frappe
from frappe.model.workflow import apply_workflow
from frappe.tests import IntegrationTestCase

from agrims.agrims.doctype.field_work_plan.test_field_work_plan import make_activity
from agrims.tests.utils import make_block, make_employee

IGNORE_TEST_RECORD_DEPENDENCIES = ["Company", "Employee", "Item", "UOM", "User"]


def make_entry(activity: str = "Test Weeding", block: str = "TB-01", **values):
	entry = {
		"doctype": "Field Work Entry",
		"work_date": "2026-12-10",
		"block": block,
		"field_activity": make_activity(activity),
		"quantity": 2,
	}
	return frappe.get_doc({**entry, **values})


class TestFieldWorkEntry(IntegrationTestCase):
	def setUp(self):
		make_block()

	def test_crop_estate_and_field_come_from_block(self):
		entry = make_entry().insert()
		self.assertEqual((entry.crop, entry.estate, entry.field), ("Test Coffee", "Test Estate", "TF-01"))

	def test_end_time_before_start_time_is_rejected(self):
		with self.assertRaises(frappe.ValidationError):
			make_entry(start_time="10:00:00", end_time="08:00:00").insert()

	def test_worker_listed_twice_is_rejected(self):
		employee = make_employee("Twice")
		with self.assertRaises(frappe.ValidationError):
			make_entry(workers=[{"employee": employee}, {"employee": employee}]).insert()

	def test_workflow_approves_and_records_approver(self):
		entry = make_entry().insert()
		entry = apply_workflow(entry, "Submit for Approval")
		self.assertEqual(entry.workflow_state, "Pending Approval")
		entry = apply_workflow(entry, "Approve")
		self.assertEqual((entry.docstatus, entry.workflow_state), (1, "Approved"))
		self.assertEqual(entry.approved_by, frappe.session.user)

	def test_rejected_entry_can_be_resubmitted(self):
		entry = apply_workflow(make_entry().insert(), "Submit for Approval")
		entry = apply_workflow(entry, "Reject")
		self.assertEqual((entry.docstatus, entry.workflow_state), (0, "Rejected"))
		entry = apply_workflow(entry, "Submit for Approval")
		self.assertEqual(entry.workflow_state, "Pending Approval")

	def test_amendment_needs_senior_manager(self):
		workflow = frappe.get_doc("Workflow", "Field Work Entry Approval")
		approvals = {t.allowed: t.condition for t in workflow.transitions if t.action == "Approve"}
		self.assertEqual(approvals["Crops Senior Manager"], "doc.amended_from")
		self.assertEqual(approvals["Crops Manager"], "not doc.amended_from")
