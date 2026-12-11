from frappe.model.workflow import apply_workflow
from frappe.tests import IntegrationTestCase

from agrims.agrims.doctype.crew_attendance.test_crew_attendance import make_crew_attendance
from agrims.agrims.doctype.field_work_entry.test_field_work_entry import make_entry
from agrims.agrims.report.crew_attendance_exceptions.crew_attendance_exceptions import execute
from agrims.tests.utils import COMPANY, make_block, make_employee


class TestCrewAttendanceExceptions(IntegrationTestCase):
	def test_lists_attendance_and_field_work_mismatches(self):
		make_block()
		idle, absent, unrecorded, matched = (
			make_employee(n) for n in ("Idle", "Absent", "Unrecorded", "Matched")
		)
		make_crew_attendance("2026-12-10", {idle: "Present", absent: "Absent", matched: "Present"}).submit()
		workers = [{"employee": e} for e in (absent, unrecorded, matched)]
		entry = apply_workflow(make_entry(workers=workers).insert(), "Submit for Approval")
		apply_workflow(entry, "Approve")

		_columns, data = execute({"company": COMPANY, "from_date": "2026-12-10", "to_date": "2026-12-10"})
		exceptions = {row["employee"]: row["exception"] for row in data}
		self.assertEqual(exceptions.get(idle), "Present without field work")
		self.assertEqual(exceptions.get(absent), "Field work while marked absent")
		self.assertEqual(exceptions.get(unrecorded), "Field work without attendance")
		self.assertNotIn(matched, exceptions)
