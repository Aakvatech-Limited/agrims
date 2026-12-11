from frappe.tests import IntegrationTestCase

from agrims.tests.utils import make_crop, make_crop_variety


class TestCropVariety(IntegrationTestCase):
	def test_name_includes_crop(self):
		self.assertEqual(make_crop_variety("SL 28", make_crop()), "Test Coffee-SL 28")
