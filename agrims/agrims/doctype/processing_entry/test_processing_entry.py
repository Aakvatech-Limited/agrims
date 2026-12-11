import frappe
from frappe.tests import IntegrationTestCase

from agrims.tests.utils import COMPANY, make_staged_crop

IGNORE_TEST_RECORD_DEPENDENCIES = ["Company", "UOM"]


def make_processing(lot: str, from_stage: str, to_stage: str, input_kg: float, output_kg: float, **values):
	entry = {
		"doctype": "Processing Entry",
		"company": COMPANY,
		"crop": "Test Cocoa",
		"processing_date": "2028-01-20",
		"lot": lot,
		"from_stage": from_stage,
		"to_stage": to_stage,
		"input_kg": input_kg,
		"output_kg": output_kg,
	}
	return frappe.get_doc({**entry, **values}).insert()


class TestProcessingEntry(IntegrationTestCase):
	def setUp(self):
		make_staged_crop("Test Cocoa", ("Cherry", "Parchment", "Green"), start_month=7)

	def test_sets_crop_year_and_outturn(self):
		entry = make_processing("PE-LOT-1", "Cherry", "Parchment", 100, 20)
		self.assertEqual((entry.crop_year, entry.outturn_percent), ("2027-2028", 20))

	def test_stages_must_follow_crop_order(self):
		with self.assertRaises(frappe.ValidationError):
			make_processing("PE-LOT-2", "Green", "Parchment", 10, 5)
		with self.assertRaises(frappe.ValidationError):
			make_processing("PE-LOT-3", "Cherry", "Parchment", 10, 15)
