frappe.ui.form.on("Block", {
	setup(frm) {
		frm.set_query("crop_variety", () => ({ filters: { crop: frm.doc.crop } }));
		frm.set_query("crop_variety", "block_events", (doc, cdt, cdn) => ({
			filters: { crop: locals[cdt][cdn].crop },
		}));
	},
	crop(frm) {
		frm.set_value("crop_variety", null);
	},
});
