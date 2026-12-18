frappe.ui.form.on("Harvest Entry", {
	onload(frm) {
		// Amend copies the cancelled stock entry link; this amendment posts its own.
		if (frm.is_new() && frm.doc.amended_from) frm.set_value("stock_entry", null);
	},
	setup(frm) {
		frm.set_query("employee", "workers", () => ({ filters: { status: "Active" } }));
	},
	refresh(frm) {
		frm.trigger("set_produce_types");
	},
	crop(frm) {
		frm.trigger("set_produce_types");
	},
	async set_produce_types(frm) {
		if (!frm.doc.crop) return;
		const crop = await frappe.db.get_doc("Crop", frm.doc.crop);
		const options = crop.produce_types.map((row) => row.produce_type);
		frm.set_df_property("produce_type", "options", ["", ...options]);
		frm.toggle_reqd("produce_type", options.length > 0);
	},
});
