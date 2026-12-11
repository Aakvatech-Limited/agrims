frappe.ui.form.on("Agrims Settings", {
	setup(frm) {
		frm.set_query("account", "employer_contributions", (doc, cdt, cdn) => ({
			filters: {
				company: locals[cdt][cdn].company,
				root_type: "Expense",
				is_group: 0,
			},
		}));
	},
});
