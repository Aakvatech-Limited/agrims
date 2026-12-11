import frappe
from frappe.tests import IntegrationTestCase
from frappe.utils import add_days, today

from agrims.tests.utils import COMPANY, make_employee

# The site has its own company and fiscal year; ERPNext test companies would overlap them.
IGNORE_TEST_RECORD_DEPENDENCIES = ["Company", "Employee", "Attendance"]


def make_crew_attendance(attendance_date: str, statuses: dict[str, str]):
	supervisor = make_employee("Supervisor")
	crew_name = f"Test Crew {frappe.generate_hash(length=6)}"
	frappe.get_doc(
		{"doctype": "Crew", "crew_name": crew_name, "company": COMPANY, "supervisor": supervisor}
	).insert()
	return frappe.get_doc(
		{
			"doctype": "Crew Attendance",
			"crew": crew_name,
			"attendance_date": attendance_date,
			"workers": [{"employee": employee, "status": status} for employee, status in statuses.items()],
		}
	).insert()


class TestCrewAttendance(IntegrationTestCase):
	def test_submit_marks_and_cancel_cancels_hrms_attendance(self):
		present, half_day = make_employee("Present"), make_employee("Half")
		crew_attendance = make_crew_attendance(today(), {present: "Present", half_day: "Half Day"})
		crew_attendance.submit()

		statuses = {
			row.employee: frappe.db.get_value("Attendance", row.attendance, ["status", "docstatus"])
			for row in crew_attendance.workers
		}
		self.assertEqual(statuses, {present: ("Present", 1), half_day: ("Half Day", 1)})

		crew_attendance.cancel()
		self.assertEqual(
			frappe.db.get_value("Attendance", crew_attendance.workers[0].attendance, "docstatus"), 2
		)

	def test_future_date_is_rejected(self):
		with self.assertRaises(frappe.ValidationError):
			make_crew_attendance(add_days(today(), 1), {make_employee("Future"): "Present"})
