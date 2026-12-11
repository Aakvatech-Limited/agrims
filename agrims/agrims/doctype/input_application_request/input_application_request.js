frappe.ui.form.on("Input Application Request", {
	setup(frm) {
		frm.set_query("block", () => ({ filters: { field: frm.doc.field } }));
		frm.set_query("pest_scouting", () => ({
			filters: { docstatus: 1, field: frm.doc.field },
		}));
		frm.set_query("source_warehouse", () => ({
			filters: { company: frm.doc.company, is_group: 0 },
		}));
	},
});
