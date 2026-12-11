from frappe.tests import IntegrationTestCase

from agrims.agrims.doctype.harvest_entry.test_harvest_entry import make_harvest
from agrims.agrims.report.harvest_uom_reconciliation.harvest_uom_reconciliation import execute
from agrims.agrims.report.weekly_harvest_report.test_weekly_harvest_report import approve
from agrims.tests.utils import COMPANY, make_block, make_employee


class TestHarvestUOMReconciliation(IntegrationTestCase):
	def test_compares_counted_and_weighed_kg(self):
		make_block("TB-WEIGH")
		picker = make_employee("Weighed")
		approve(make_harvest([{"employee": picker, "quantity": 10}], block="TB-WEIGH", weighed_kg=170))
		approve(make_harvest([{"employee": make_employee("Unweighed"), "quantity": 5}], block="TB-WEIGH"))

		_columns, data = execute({"company": COMPANY, "from_date": "2026-12-10", "to_date": "2026-12-10"})
		row = next(r for r in data if r.block == "TB-WEIGH")
		self.assertEqual(
			(row.counted_kg, row.weighed_kg, row.difference_kg, row.kg_per_unit), (270, 170, -10, 17)
		)
