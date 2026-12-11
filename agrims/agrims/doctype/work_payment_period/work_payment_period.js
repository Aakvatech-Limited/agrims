frappe.ui.form.on("Work Payment Period", {
	onload(frm) {
		// Amend copies the cancelled journal entry link; this amendment posts its own.
		if (frm.is_new() && frm.doc.amended_from) frm.set_value("journal_entry", null);
	},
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
