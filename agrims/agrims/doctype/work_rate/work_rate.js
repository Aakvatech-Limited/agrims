frappe.ui.form.on("Work Rate", {
	setup(frm) {
		frm.set_query("field_activity", () => ({ filters: { disabled: 0 } }));
	},
});
