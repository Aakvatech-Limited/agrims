frappe.ui.form.on("Pest Scouting", {
	setup(frm) {
		frm.set_query("pest_disease", "observations", () => ({
			query: "agrims.agrims.doctype.pest_disease.pest_disease.get_pest_diseases_for_crop",
			filters: { crop: frm.doc.crop },
		}));
	},
	refresh(frm) {
		if (frm.doc.docstatus === 1) {
			frm.add_custom_button(
				__("Input Application Request"),
				() => {
					frappe.new_doc("Input Application Request", {
						field: frm.doc.field,
						block: frm.doc.block,
						pest_scouting: frm.doc.name,
					});
				},
				__("Create")
			);
		}
	},
});
