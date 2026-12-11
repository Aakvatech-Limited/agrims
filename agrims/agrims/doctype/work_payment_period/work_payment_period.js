frappe.ui.form.on("Work Payment Period", {
	setup(frm) {
		frm.set_query("estate", () => ({ filters: { company: frm.doc.company } }));
		frm.set_query("salary_component", () => ({ filters: { type: "Earning" } }));
	},
	refresh(frm) {
		if (frm.doc.docstatus === 0 && !frm.is_new()) {
			frm.add_custom_button(__("Get Work and Harvest"), () =>
				frm.call("get_employees").then(() => frm.reload_doc())
			);
		}
	},
});
