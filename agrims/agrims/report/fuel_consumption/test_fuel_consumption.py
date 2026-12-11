from frappe.tests import IntegrationTestCase
from frappe.utils import today

from agrims.agrims.doctype.fuel_issue.test_fuel_issue import make_fuel_issue, make_vehicle, stock_fuel
from agrims.agrims.report.fuel_consumption.fuel_consumption import execute
from agrims.tests.utils import COMPANY


class TestFuelConsumption(IntegrationTestCase):
	def test_fuel_per_km_uses_fuel_after_first_reading(self):
		stock_fuel(500)
		vehicle = make_vehicle("T 200 AGR")
		make_fuel_issue(50, 1000, vehicle=vehicle, posting_date=today()).submit()
		make_fuel_issue(30, 1200, vehicle=vehicle, posting_date=today()).submit()
		make_fuel_issue(20, 1400, vehicle=vehicle, posting_date=today()).submit()

		filters = {"company": COMPANY, "from_date": today(), "to_date": today(), "vehicle": vehicle}
		[row] = execute(filters)[1]
		self.assertEqual((row["qty"], row["usage"], row["fuel_per_unit"]), (100, 400, 0.125))
