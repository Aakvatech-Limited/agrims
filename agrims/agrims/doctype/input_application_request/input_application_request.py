import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt

from agrims.dimensions import set_estate_and_field_from_block


class InputApplicationRequest(Document):
	def validate(self):
		if self.block and frappe.get_cached_value("Block", self.block, "field") != self.field:
			frappe.throw(_("Block {0} is not in field {1}.").format(self.block, self.field))
		set_estate_and_field_from_block(self)
		for row in self.items:
			row.quantity = flt(row.application_rate) * flt(self.area)

	def on_submit(self):
		self.db_set({"approved_by": frappe.session.user, "material_request": self.make_material_request()})

	def on_cancel(self):
		if not self.material_request:
			return
		if frappe.db.get_value("Material Request", self.material_request, "docstatus") == 1:
			frappe.throw(_("Cancel Material Request {0} first.").format(self.material_request))
		material_request = self.material_request
		self.db_set("material_request", None)
		# The draft was created by this request on submit, so it is removed with it.
		frappe.delete_doc("Material Request", material_request, ignore_permissions=True)

	def make_material_request(self) -> str:
		"""Create a draft Material Issue request for the inputs."""
		request = frappe.get_doc(
			{
				"doctype": "Material Request",
				"material_request_type": "Material Issue",
				"company": self.company,
				"transaction_date": self.request_date,
				"schedule_date": self.request_date,
				"set_warehouse": self.source_warehouse,
				"items": [
					{
						"item_code": row.item_code,
						"qty": row.quantity,
						"schedule_date": self.request_date,
						"warehouse": self.source_warehouse,
						"estate": self.estate,
						"field": self.field,
					}
					for row in self.items
				],
			}
		)
		# Approving the request authorises the issue; the draft is then handled by stock users.
		request.insert(ignore_permissions=True)
		return request.name
