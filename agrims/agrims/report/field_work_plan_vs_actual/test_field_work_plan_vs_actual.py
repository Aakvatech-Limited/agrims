import frappe
from frappe.model.workflow import apply_workflow
from frappe.tests import IntegrationTestCase

from agrims.agrims.doctype.field_work_entry.test_field_work_entry import make_entry
from agrims.agrims.doctype.field_work_plan.test_field_work_plan import make_activity, make_plan
from agrims.agrims.report.field_work_plan_vs_actual.field_work_plan_vs_actual import execute
from agrims.tests.utils import COMPANY, make_block


class TestFieldWorkPlanVsActual(IntegrationTestCase):
	def test_compares_planned_and_approved_quantities(self):
		make_block()
		activity = make_activity(f"Test Pruning {frappe.generate_hash(length=6)}")
		make_plan(activity).insert().submit()
		entry = apply_workflow(make_entry(activity, quantity=4).insert(), "Submit for Approval")
		apply_workflow(entry, "Approve")
		make_entry(activity, quantity=100).insert()

		_columns, data = execute(
			{"company": COMPANY, "from_date": "2026-12-01", "to_date": "2026-12-31", "estate": "Test Estate"}
		)
		row = next(r for r in data if r["field_activity"] == activity)
		self.assertEqual(
			(row["planned_quantity"], row["actual_quantity"], row["variance"], row["completion"]),
			(10, 4, -6, 40),
		)
