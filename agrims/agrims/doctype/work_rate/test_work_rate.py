import frappe
from frappe.tests import IntegrationTestCase

from agrims.agrims.doctype.work_rate.work_rate import get_work_rate
from agrims.tests.utils import COMPANY, make_crop

# The site has its own company and fiscal year; ERPNext test companies would overlap them.
IGNORE_TEST_RECORD_DEPENDENCIES = ["Company", "UOM", "User"]


def make_harvest_rate(rate: float, effective_from: str, crop: str | None = None):
	return frappe.get_doc(
		{
			"doctype": "Work Rate",
			"company": COMPANY,
			"rate_for": "Harvest UOM",
			"harvest_uom": "Debe",
			"crop": crop,
			"rate": rate,
			"effective_from": effective_from,
		}
	).insert()


class TestWorkRate(IntegrationTestCase):
	def test_submit_records_approver(self):
		work_rate = make_harvest_rate(500, "2031-01-01")
		work_rate.submit()
		self.assertEqual(work_rate.approved_by, frappe.session.user)

	def test_latest_effective_rate_and_crop_rate_win(self):
		crop = make_crop()
		make_harvest_rate(400, "2026-01-01").submit()
		make_harvest_rate(450, "2026-06-01").submit()
		make_harvest_rate(600, "2026-01-01", crop).submit()
		make_harvest_rate(999, "2026-01-01", make_crop("Test Rice"))

		self.assertEqual(get_work_rate(COMPANY, "2026-03-01", harvest_uom="Debe"), 400)
		self.assertEqual(get_work_rate(COMPANY, "2026-07-01", harvest_uom="Debe"), 450)
		self.assertEqual(get_work_rate(COMPANY, "2026-07-01", crop=crop, harvest_uom="Debe"), 600)
		self.assertEqual(get_work_rate(COMPANY, "2025-01-01", harvest_uom="Debe"), 0)

	def test_same_rate_twice_is_rejected(self):
		make_harvest_rate(500, "2030-02-01").submit()
		with self.assertRaises(frappe.ValidationError):
			make_harvest_rate(550, "2030-02-01")
