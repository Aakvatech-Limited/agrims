frappe.ui.form.on("Field Work Plan", {
	setup(frm) {
		frm.set_query("estate", () => ({ filters: { company: frm.doc.company } }));
		for (const table of ["activities", "materials"]) {
			frm.set_query("block", table, () => ({ filters: { estate: frm.doc.estate } }));
		}
		frm.set_query("field_activity", "activities", () => ({ filters: { disabled: 0 } }));
	},
});
