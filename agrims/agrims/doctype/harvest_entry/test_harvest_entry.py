import frappe
from frappe.model.workflow import apply_workflow
from frappe.tests import IntegrationTestCase

from agrims.tests.utils import make_block, make_crop, make_employee

IGNORE_TEST_RECORD_DEPENDENCIES = ["Company", "Employee", "UOM", "User", "Stock Entry"]


def make_harvest(workers: list[dict], **values):
	harvest = {"doctype": "Harvest Entry", "harvest_date": "2026-12-10", "block": "TB-01", "workers": workers}
	return frappe.get_doc({**harvest, **values})


class TestHarvestEntry(IntegrationTestCase):
	def setUp(self):
		make_block()

	def test_kg_and_totals_use_crop_conversion(self):
		picker = make_employee("Picker")
		harvest = make_harvest([{"employee": picker, "quantity": 3, "tally_marker": "Red"}]).insert()
		self.assertEqual((harvest.harvest_uom, harvest.kg_per_harvest_uom), ("Debe", 18))
		self.assertEqual((harvest.total_quantity, harvest.total_kg, harvest.workers[0].kg), (3, 54, 54))
		self.assertEqual((harvest.crop, harvest.estate), ("Test Coffee", "Test Estate"))

	def test_ticket_difference_is_flagged(self):
		picker = make_employee("Ticket")
		harvest = make_harvest([{"employee": picker, "quantity": 3, "ticket_quantity": 4}]).insert()
		self.assertTrue(harvest.has_ticket_difference)

	def test_produce_type_must_belong_to_crop(self):
		crop = frappe.get_doc("Crop", make_crop("Test Produce Coffee"))
		crop.set("produce_types", [{"produce_type": "Cherry"}, {"produce_type": "Mbuni"}])
		crop.save()
		make_block("TB-PRODUCE", crop=crop.name)
		picker = make_employee("Produce")
		with self.assertRaises(frappe.ValidationError):
			make_harvest(
				[{"employee": picker, "quantity": 1}], block="TB-PRODUCE", produce_type="Parchment"
			).insert()
		make_harvest([{"employee": picker, "quantity": 1}], block="TB-PRODUCE", produce_type="Mbuni").insert()

	def test_worker_listed_twice_is_rejected(self):
		picker = make_employee("Twice")
		with self.assertRaises(frappe.ValidationError):
			make_harvest([{"employee": picker, "quantity": 1}, {"employee": picker, "quantity": 2}]).insert()

	def test_approval_workflow(self):
		picker = make_employee("Approved")
		harvest = apply_workflow(
			make_harvest([{"employee": picker, "quantity": 2}]).insert(), "Submit for Approval"
		)
		harvest = apply_workflow(harvest, "Approve")
		self.assertEqual((harvest.docstatus, harvest.approved_by), (1, frappe.session.user))
