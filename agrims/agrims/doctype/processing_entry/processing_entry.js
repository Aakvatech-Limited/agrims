frappe.ui.form.on("Processing Entry", {
	setup(frm) {
		for (const fieldname of ["from_stage", "to_stage"]) {
			frm.set_query(fieldname, () => ({
				query: "agrims.agrims.doctype.processing_entry.processing_entry.get_crop_stages",
				filters: { crop: frm.doc.crop },
			}));
		}
	},
});
