frappe.ui.form.on("Field Work Entry", {
	setup(frm) {
		frm.set_query("field_activity", () => ({ filters: { disabled: 0 } }));
		frm.set_query("field_work_plan", () => ({
			filters: { docstatus: 1, estate: frm.doc.estate || undefined },
		}));
		frm.set_query("supervisor", () => ({ filters: { status: "Active" } }));
		frm.set_query("employee", "workers", () => ({ filters: { status: "Active" } }));
	},
});
