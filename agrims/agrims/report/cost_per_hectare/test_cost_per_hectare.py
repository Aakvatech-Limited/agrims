from frappe.tests import IntegrationTestCase

from agrims.agrims.report.cost_per_hectare.cost_per_hectare import execute
from agrims.agrims.report.cost_per_kg.test_cost_per_kg import make_cocoa_year
from agrims.tests.utils import COMPANY


class TestCostPerHectare(IntegrationTestCase):
	def test_block_and_month_cost_per_hectare(self):
		make_cocoa_year()
		filters = {
			"company": COMPANY,
			"from_date": "2028-01-01",
			"to_date": "2028-01-31",
			"crop": "Test Cocoa",
		}

		[row] = execute({**filters, "group_by": "Block"})[1]
		self.assertEqual((row.group, row.cost, row.area, row.cost_per_hectare), ("TB-COCOA", 900, 3, 300))

		[row] = execute({**filters, "group_by": "Month"})[1]
		self.assertEqual((row.group, row.cost, row.cost_per_hectare), ("2028-01", 900, 300))
