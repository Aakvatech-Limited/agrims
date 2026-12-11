import frappe
from frappe.query_builder.functions import Sum

DIMENSION_FIELDS = ("estate", "field", "block", "field_activity", "crop")


def get_expenses(company: str, from_date, to_date, group_by: tuple = (), **dimensions) -> list:
	"""Expense posted in a period, summed per group. A dimension value of "" matches empty."""
	gl = frappe.qb.DocType("GL Entry")
	account = frappe.qb.DocType("Account")
	query = (
		frappe.qb.from_(gl)
		.join(account)
		.on(gl.account == account.name)
		.select(*[gl[field] for field in group_by], (Sum(gl.debit) - Sum(gl.credit)).as_("cost"))
		.where(gl.company == company)
		.where(gl.is_cancelled == 0)
		.where(account.root_type == "Expense")
		.where(gl.posting_date[from_date:to_date])
	)
	for field, value in dimensions.items():
		if value == "":
			query = query.where(gl[field].isnull() | (gl[field] == ""))
		elif value:
			query = query.where(gl[field] == value)
	if group_by:
		query = query.groupby(*[gl[field] for field in group_by])
	return query.run(as_dict=True)


def get_block_areas(company: str, **filters) -> list:
	filters = {key: value for key, value in filters.items() if value}
	return frappe.get_all(
		"Block",
		filters={"company": company, "status": ["!=", "Inactive"], **filters},
		fields=["name", "estate", "crop", "area_hectares"],
	)
