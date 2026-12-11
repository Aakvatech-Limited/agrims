import frappe
from frappe.tests import IntegrationTestCase

from agrims.dimensions import set_estate_and_field_from_block
from agrims.tests.utils import COMPANY, make_block


class TestDimensions(IntegrationTestCase):
	def test_rows_get_estate_and_field_from_block(self):
		block = make_block()
		journal_entry = frappe.get_doc(
			{
				"doctype": "Journal Entry",
				"company": COMPANY,
				"block": block.name,
				"accounts": [{"account": "Cash - ATE", "block": block.name, "field": "wrong"}],
			}
		)
		set_estate_and_field_from_block(journal_entry)
		row = journal_entry.accounts[0]
		self.assertEqual((row.estate, row.field), ("Test Estate", "TF-01"))
