from collections import defaultdict

import frappe
from frappe import _
from frappe.utils import flt


class LabourCostJournal:
	"""Move a period's labour cost, and the employer share, onto the allocation dimensions."""

	def __init__(self, period):
		self.period = period
		self.precision = frappe.get_precision("Journal Entry Account", "debit_in_account_currency")

	@property
	def wage_account(self) -> str:
		account = frappe.db.get_value(
			"Salary Component Account",
			{"parent": self.period.salary_component, "company": self.period.company},
			"account",
		)
		if not account:
			frappe.throw(
				_("Set the {0} account of Salary Component {1}.").format(
					self.period.company, self.period.salary_component
				)
			)
		return account

	@property
	def employer_contributions(self) -> list:
		return [
			row
			for row in frappe.get_single("Agrims Settings").employer_contributions
			if row.company == self.period.company
		]

	def get_accounts(self) -> list:
		lines = self.get_lines(self.wage_account, 100)
		for contribution in self.employer_contributions:
			lines += self.get_lines(contribution.account, contribution.rate)
		return lines

	def get_lines(self, account: str, rate: float) -> list:
		debits = []
		for allocation in self.period.allocations:
			amount = flt(allocation.amount * flt(rate) / 100, self.precision)
			if amount:
				debits.append(
					{
						**self.get_dimensions(allocation),
						"account": account,
						"debit_in_account_currency": amount,
					}
				)
		total = sum(line["debit_in_account_currency"] for line in debits)
		return [*debits, {"account": account, "credit_in_account_currency": total}] if total else []

	@staticmethod
	def get_dimensions(allocation) -> dict:
		return {key: allocation.get(key) for key in ("estate", "field", "block", "field_activity", "crop")}

	def make(self) -> str | None:
		accounts = self.get_accounts()
		if not accounts:
			return None
		journal = frappe.get_doc(
			{
				"doctype": "Journal Entry",
				"company": self.period.company,
				"posting_date": self.period.payroll_date,
				"user_remark": _("Labour cost allocation for {0}").format(self.period.name),
				"accounts": accounts,
			}
		)
		# Built only from the submitted period; HR submitters may have no Journal Entry rights.
		journal.flags.ignore_permissions = True
		journal.insert()
		journal.submit()
		return journal.name
