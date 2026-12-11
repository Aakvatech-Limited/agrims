import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import getdate, today


class CrewAttendance(Document):
	def validate(self):
		if getdate(self.attendance_date) > getdate(today()):
			frappe.throw(_("Attendance cannot be marked for a future date."))
		employees = [row.employee for row in self.workers]
		duplicates = {employee for employee in employees if employees.count(employee) > 1}
		if duplicates:
			frappe.throw(_("Employees listed twice: {0}").format(", ".join(sorted(duplicates))))

	def on_submit(self):
		for row in self.workers:
			row.db_set("attendance", self.make_attendance(row).name)

	def on_cancel(self):
		for row in self.workers:
			if row.attendance:
				attendance = frappe.get_doc("Attendance", row.attendance)
				# Cancelling the crew attendance is the approval to cancel its rows.
				attendance.flags.ignore_permissions = True
				attendance.cancel()

	def make_attendance(self, row):
		attendance = frappe.get_doc(
			{
				"doctype": "Attendance",
				"employee": row.employee,
				"attendance_date": self.attendance_date,
				"company": self.company,
				"status": row.status,
				"half_day_status": "Absent" if row.status == "Half Day" else None,
			}
		)
		# Submitting the crew attendance is the approval of its rows.
		attendance.flags.ignore_permissions = True
		attendance.submit()
		return attendance
