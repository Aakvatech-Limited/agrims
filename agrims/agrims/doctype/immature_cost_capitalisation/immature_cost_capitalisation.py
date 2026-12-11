import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt

from agrims.agrims.doctype.block.block import get_immature_blocks
from agrims.costing import get_expenses

LINE_FIELDS = ("block", "estate", "field", "crop", "field_activity", "account")


class ImmatureCostCapitalisation(Document):
	"""Move a period's expense on Immature blocks to the company's immature asset account."""

	def validate(self):
		if self.from_date > self.to_date:
			frappe.throw(_("From Date must be on or before To Date."))
		self.set_lines()

	@property
	def asset_account(self) -> str:
		for row in frappe.get_single("Agrims Settings").immature_cost_settings:
			if row.company == self.company and row.treatment == "Capitalise" and row.asset_account:
				return row.asset_account
		frappe.throw(
			_("Set Capitalise with an asset account for {0} in Agrims Settings.").format(self.company)
		)

	def set_lines(self):
		immature = get_immature_blocks(self.company)
		self.lines = []
		for row in get_expenses(self.company, self.from_date, self.to_date, group_by=LINE_FIELDS):
			if row.block in immature and flt(row.cost) > 0:
				self.append("lines", {**{key: row[key] for key in LINE_FIELDS}, "amount": row.cost})
		self.total_amount = sum(flt(line.amount) for line in self.lines)

	def on_submit(self):
		if not self.lines:
			frappe.throw(_("No expense on Immature blocks in this period."))
		self.db_set("journal_entry", self.make_journal_entry())

	def on_cancel(self):
		if self.journal_entry:
			journal = frappe.get_doc("Journal Entry", self.journal_entry)
			# Created by this document; Crops Managers may have no Journal Entry rights.
			journal.flags.ignore_permissions = True
			journal.cancel()

	def make_journal_entry(self) -> str:
		asset_account, accounts = self.asset_account, []
		for line in self.lines:
			dimensions = {key: line.get(key) for key in LINE_FIELDS if key != "account"}
			accounts.append(
				{**dimensions, "account": asset_account, "debit_in_account_currency": line.amount}
			)
			accounts.append(
				{**dimensions, "account": line.account, "credit_in_account_currency": line.amount}
			)
		journal = frappe.get_doc(
			{
				"doctype": "Journal Entry",
				"company": self.company,
				"posting_date": self.posting_date,
				"user_remark": _("Immature block cost capitalisation {0}").format(self.name),
				"accounts": accounts,
			}
		)
		# Built only from this submitted document; Crops Managers may have no Journal Entry rights.
		journal.flags.ignore_permissions = True
		journal.insert()
		journal.submit()
		return journal.name
