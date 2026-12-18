frappe.ui.form.on("Harvest Lot", {
	onload(frm) {
		// Amend copies the cancelled stock entry link; this amendment posts its own.
		if (frm.is_new() && frm.doc.amended_from) frm.set_value("stock_entry", null);
	},
	refresh(frm) {
		frm.trigger("set_produce_types");
		if (frm.doc.docstatus === 0) {
			frm.add_custom_button(__("Get Harvest Entries"), () => {
				if (!frm.doc.block || !frm.doc.lot_date) {
					frappe.msgprint(__("Set the Lot Date and Block first."));
					return;
				}
				frm.call("set_harvest_entries").then(() => frm.refresh_fields());
			});
		}
		if (frm.doc.docstatus === 1 && !frm.doc.quality_inspection) {
			frm.add_custom_button(__("Quality Inspection"), () => {
				frm.call("make_quality_inspection").then((r) =>
					frappe.set_route("Form", "Quality Inspection", r.message)
				);
			});
		}
	},
	crop(frm) {
		frm.trigger("set_produce_types");
	},
	async set_produce_types(frm) {
		if (!frm.doc.crop) return;
		const crop = await frappe.db.get_doc("Crop", frm.doc.crop);
		const options = crop.produce_types
			.filter((row) => row.receive_into_stock_on === "Harvest Lot")
			.map((row) => row.produce_type);
		frm.set_df_property("produce_type", "options", ["", ...options]);
	},
});
