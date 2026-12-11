import frappe

COMPANY = "Agrims Test Estates"


def make_crop(crop_name: str = "Test Coffee") -> str:
	if not frappe.db.exists("Crop", crop_name):
		frappe.get_doc({"doctype": "Crop", "crop_name": crop_name, "kg_per_harvest_uom": 18}).insert()
	return crop_name


def make_crop_variety(variety_name: str, crop: str) -> str:
	name = f"{crop}-{variety_name}"
	if not frappe.db.exists("Crop Variety", name):
		frappe.get_doc({"doctype": "Crop Variety", "variety_name": variety_name, "crop": crop}).insert()
	return name


def make_block(block_code: str = "TB-01", crop: str | None = None, **values) -> frappe._dict:
	"""Return a saved Block with its Estate and Field, creating what is missing."""
	if not frappe.db.exists("Estate", "Test Estate"):
		frappe.get_doc({"doctype": "Estate", "estate_name": "Test Estate", "company": COMPANY}).insert()
	if not frappe.db.exists("Field", "TF-01"):
		frappe.get_doc(
			{"doctype": "Field", "field_code": "TF-01", "field_name": "Test Field", "estate": "Test Estate"}
		).insert()
	if frappe.db.exists("Block", block_code):
		return frappe.get_doc("Block", block_code)
	block = {"doctype": "Block", "block_code": block_code, "field": "TF-01", "crop": crop or make_crop()}
	return frappe.get_doc({**block, **values}).insert()


def make_employee(first_name: str) -> str:
	"""Return a new Casual employee with a unique last name."""
	return (
		frappe.get_doc(
			{
				"doctype": "Employee",
				"first_name": first_name,
				"last_name": frappe.generate_hash(length=8),
				"gender": "Male",
				"date_of_birth": "1992-02-02",
				"date_of_joining": "2026-01-01",
				"company": COMPANY,
				"employment_type": "Casual",
			}
		)
		.insert()
		.name
	)


def make_produce_stage(stage_name: str) -> str:
	if not frappe.db.exists("Produce Stage", stage_name):
		frappe.get_doc({"doctype": "Produce Stage", "stage_name": stage_name}).insert()
	return stage_name


def make_staged_crop(crop_name: str, stages: tuple, start_month: int = 1) -> frappe._dict:
	"""Return a crop with produce stages and a crop year start month."""
	crop = frappe.get_doc("Crop", make_crop(crop_name))
	crop.crop_year_start_month = start_month
	crop.set("produce_stages", [{"produce_stage": make_produce_stage(stage)} for stage in stages])
	return crop.save()
