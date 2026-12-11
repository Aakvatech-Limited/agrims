import frappe
from frappe import _

PRESENT = ("Present", "Half Day")


def execute(filters=None):
	filters = frappe._dict(filters or {})
	attendance = {(r.attendance_date, r.employee): r for r in get_attendance(filters)}
	work = {}
	for r in get_field_work(filters):
		work.setdefault((r.work_date, r.employee), []).append(r)

	data = []
	for key, row in attendance.items():
		if row.status in PRESENT and key not in work:
			data.append(make_row(key, row.employee_name, row, [], _("Present without field work")))
	for key, entries in work.items():
		row = attendance.get(key)
		if not row:
			data.append(
				make_row(key, entries[0].employee_name, None, entries, _("Field work without attendance"))
			)
		elif row.status not in PRESENT:
			data.append(make_row(key, row.employee_name, row, entries, _("Field work while marked absent")))
	return get_columns(), sorted(data, key=lambda r: (r["date"], r["employee"]))


def make_row(key, employee_name, attendance, entries, exception) -> dict:
	return {
		"date": key[0],
		"employee": key[1],
		"employee_name": employee_name,
		"attendance_status": attendance.status if attendance else None,
		"crew_attendance": attendance.crew_attendance if attendance else None,
		"field_work_entries": ", ".join(entry.name for entry in entries),
		"exception": exception,
	}


def get_attendance(filters) -> list:
	sheet = frappe.qb.DocType("Crew Attendance")
	row = frappe.qb.DocType("Crew Attendance Row")
	query = (
		frappe.qb.from_(row)
		.join(sheet)
		.on(row.parent == sheet.name)
		.select(
			sheet.attendance_date,
			sheet.name.as_("crew_attendance"),
			row.employee,
			row.employee_name,
			row.status,
		)
		.where(sheet.docstatus == 1)
		.where(sheet.company == filters.company)
		.where(sheet.attendance_date[filters.from_date : filters.to_date])
	)
	if filters.estate:
		query = query.where(sheet.estate == filters.estate)
	return query.run(as_dict=True)


def get_field_work(filters) -> list:
	entry = frappe.qb.DocType("Field Work Entry")
	worker = frappe.qb.DocType("Field Work Entry Worker")
	query = (
		frappe.qb.from_(worker)
		.join(entry)
		.on(worker.parent == entry.name)
		.select(entry.name, entry.work_date, worker.employee, worker.employee_name)
		.where(entry.docstatus == 1)
		.where(entry.company == filters.company)
		.where(entry.work_date[filters.from_date : filters.to_date])
	)
	if filters.estate:
		query = query.where(entry.estate == filters.estate)
	return query.run(as_dict=True)


def get_columns() -> list[dict]:
	return [
		{"fieldname": "date", "label": _("Date"), "fieldtype": "Date", "width": 100},
		{
			"fieldname": "employee",
			"label": _("Employee"),
			"fieldtype": "Link",
			"options": "Employee",
			"width": 130,
		},
		{"fieldname": "employee_name", "label": _("Employee Name"), "fieldtype": "Data", "width": 160},
		{"fieldname": "attendance_status", "label": _("Attendance"), "fieldtype": "Data", "width": 100},
		{
			"fieldname": "crew_attendance",
			"label": _("Crew Attendance"),
			"fieldtype": "Link",
			"options": "Crew Attendance",
			"width": 150,
		},
		{
			"fieldname": "field_work_entries",
			"label": _("Field Work Entries"),
			"fieldtype": "Data",
			"width": 200,
		},
		{"fieldname": "exception", "label": _("Exception"), "fieldtype": "Data", "width": 220},
	]
