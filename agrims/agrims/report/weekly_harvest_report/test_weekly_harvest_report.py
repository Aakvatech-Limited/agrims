from frappe.model.workflow import apply_workflow
from frappe.tests import IntegrationTestCase

from agrims.agrims.doctype.harvest_entry.test_harvest_entry import make_harvest
from agrims.agrims.report.weekly_harvest_report.weekly_harvest_report import execute
from agrims.tests.utils import COMPANY, make_block, make_employee


def approve(harvest):
	return apply_workflow(apply_workflow(harvest.insert(), "Submit for Approval"), "Approve")


class TestWeeklyHarvestReport(IntegrationTestCase):
	def test_groups_approved_harvest_by_worker_and_block(self):
		make_block()
		picker = make_employee("Weekly")
		approve(make_harvest([{"employee": picker, "quantity": 3}], harvest_date="2026-12-08"))
		approve(make_harvest([{"employee": picker, "quantity": 2}], harvest_date="2026-12-09"))
		make_harvest([{"employee": picker, "quantity": 50}], harvest_date="2026-12-09").insert()

		filters = {
			"company": COMPANY,
			"from_date": "2026-12-07",
			"to_date": "2026-12-13",
			"group_by": "Worker",
		}
		row = next(r for r in execute(filters)[1] if r.group_value == picker)
		self.assertEqual((row.quantity, row.kg, row.entries, row.harvest_uom), (5, 90, 2, "Debe"))

		filters["group_by"] = "Block"
		self.assertIn("TB-01", [r.group_value for r in execute(filters)[1]])
