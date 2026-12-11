from collections import defaultdict

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt, getdate

from agrims.agrims.doctype.work_rate.work_rate import get_work_rate

PER_WORKER_RATE_TYPES = ("Daily", "Weekly")


class WorkPaymentPeriod(Document):
	def validate(self):
		if getdate(self.from_date) > getdate(self.to_date):
			frappe.throw(_("From Date must be on or before To Date."))
		self.validate_no_overlap()
		for row in self.employees:
			row.total_amount = sum(
				flt(value)
				for value in (row.harvest_amount, row.work_amount, row.carried_forward, row.adjustment)
			)
		self.total_amount = sum(flt(row.total_amount) for row in self.employees)

	def before_submit(self):
		paid = [row.employee for row in self.employees if flt(row.total_amount) > 0]
		with_structure = frappe.get_all(
			"Salary Structure Assignment",
			filters={"docstatus": 1, "employee": ["in", paid], "from_date": ["<=", self.payroll_date]},
			pluck="employee",
		)
		missing = sorted(set(paid) - set(with_structure))
		if missing:
			frappe.throw(
				_("Assign a Salary Structure before paying these employees: {0}").format(", ".join(missing))
			)

	def on_submit(self):
		for row in self.employees:
			if flt(row.total_amount) > 0:
				row.db_set("additional_salary", self.make_additional_salary(row))
		self.db_set("approved_by", frappe.session.user)

	def on_cancel(self):
		for row in self.employees:
			if (
				row.additional_salary
				and frappe.db.get_value("Additional Salary", row.additional_salary, "docstatus") == 1
			):
				frappe.get_doc("Additional Salary", row.additional_salary).cancel()

	def validate_no_overlap(self):
		period = frappe.qb.DocType("Work Payment Period")
		query = (
			frappe.qb.from_(period)
			.select(period.name)
			.where(period.docstatus == 1)
			.where(period.company == self.company)
			.where(period.name != self.name)
			.where(period.from_date <= self.to_date)
			.where(period.to_date >= self.from_date)
		)
		if self.estate:
			query = query.where(
				(period.estate == self.estate) | period.estate.isnull() | (period.estate == "")
			)
		overlap = query.run()
		if overlap:
			frappe.throw(_("Work Payment Period {0} already covers these dates.").format(overlap[0][0]))

	@frappe.whitelist()
	def get_employees(self):
		"""Fill the employees with approved harvest and field work of the period."""
		self.check_permission("write")
		adjustments = {row.employee: (row.adjustment, row.adjustment_reason) for row in self.employees}
		harvest, work = self.get_harvest_amounts(), self.get_work_amounts()
		carried = self.get_carried_forward()
		self.set("employees", [])
		for employee in sorted(set(harvest) | set(work) | set(carried)):
			adjustment, reason = adjustments.get(employee, (0, None))
			self.append(
				"employees",
				{
					"employee": employee,
					"harvest_amount": harvest.get(employee, 0),
					"work_amount": work.get(employee, 0),
					"carried_forward": carried.get(employee, 0),
					"adjustment": adjustment,
					"adjustment_reason": reason,
				},
			)
		self.save()

	def get_harvest_amounts(self) -> dict:
		entry = frappe.qb.DocType("Harvest Entry")
		worker = frappe.qb.DocType("Harvest Entry Worker")
		rows = self.filter_period(
			frappe.qb.from_(worker)
			.join(entry)
			.on(worker.parent == entry.name)
			.select(
				entry.harvest_date.as_("date"),
				entry.crop,
				entry.harvest_uom,
				worker.employee,
				worker.quantity,
			)
			.where(entry.harvest_type != "House"),
			entry,
			entry.harvest_date,
		)
		amounts = defaultdict(float)
		rate = RateCache(self.company)
		for row in rows:
			amounts[row.employee] += flt(row.quantity) * rate.get(
				row.date, row.crop, harvest_uom=row.harvest_uom
			)
		return amounts

	def get_work_amounts(self) -> dict:
		entry = frappe.qb.DocType("Field Work Entry")
		worker = frappe.qb.DocType("Field Work Entry Worker")
		rows = self.filter_period(
			frappe.qb.from_(worker)
			.join(entry)
			.on(worker.parent == entry.name)
			.select(
				entry.name,
				entry.work_date.as_("date"),
				entry.crop,
				entry.field_activity,
				entry.quantity.as_("entry_quantity"),
				worker.employee,
				worker.quantity,
			),
			entry,
			entry.work_date,
		)
		workers_per_entry = defaultdict(int)
		for row in rows:
			workers_per_entry[row.name] += 1
		amounts = defaultdict(float)
		rate = RateCache(self.company)
		for row in rows:
			units = get_work_units(row, workers_per_entry[row.name])
			amounts[row.employee] += units * rate.get(row.date, row.crop, field_activity=row.field_activity)
		return amounts

	def filter_period(self, query, entry, date_field) -> list:
		query = (
			query.where(entry.docstatus == 1)
			.where(entry.company == self.company)
			.where(date_field[self.from_date : self.to_date])
		)
		if self.estate:
			query = query.where(entry.estate == self.estate)
		return query.run(as_dict=True)

	def get_carried_forward(self) -> dict:
		"""Negative balances of the last submitted period before this one."""
		previous = frappe.get_all(
			"Work Payment Period",
			filters={
				"docstatus": 1,
				"company": self.company,
				"estate": self.estate or ["is", "not set"],
				"to_date": ["<", self.from_date],
			},
			order_by="to_date desc",
			limit=1,
			pluck="name",
		)
		if not previous:
			return {}
		rows = frappe.get_all(
			"Work Payment Employee",
			filters={"parent": previous[0], "parenttype": "Work Payment Period", "total_amount": ["<", 0]},
			fields=["employee", "total_amount"],
		)
		return {row.employee: row.total_amount for row in rows}

	def make_additional_salary(self, row) -> str:
		salary = frappe.get_doc(
			{
				"doctype": "Additional Salary",
				"company": self.company,
				"employee": row.employee,
				"salary_component": self.salary_component,
				"amount": row.total_amount,
				"payroll_date": self.payroll_date,
				"ref_doctype": self.doctype,
				"ref_docname": self.name,
			}
		)
		salary.insert()
		salary.submit()
		return salary.name


def get_work_units(row, worker_count: int) -> float:
	"""Daily and weekly work pays one rate per worker; piece and task work pays per quantity."""
	if frappe.get_cached_value("Field Activity", row.field_activity, "rate_type") in PER_WORKER_RATE_TYPES:
		return 1
	return flt(row.quantity) or flt(row.entry_quantity) / worker_count


class RateCache:
	"""Look each approved rate up once per date, crop and activity or harvest UOM."""

	def __init__(self, company: str):
		self.company = company
		self.rates = {}

	def get(self, date, crop, field_activity=None, harvest_uom=None) -> float:
		key = (date, crop, field_activity, harvest_uom)
		if key not in self.rates:
			rate = flt(get_work_rate(self.company, date, crop, field_activity, harvest_uom))
			if not rate:
				frappe.throw(
					_("No approved Work Rate for {0} ({1}) on {2}.").format(
						field_activity or harvest_uom, crop, frappe.format(date, "Date")
					)
				)
			self.rates[key] = rate
		return self.rates[key]
