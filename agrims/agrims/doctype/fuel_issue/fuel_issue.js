frappe.ui.form.on("Fuel Issue", {
	setup(frm) {
		frm.set_query("item_code", () => ({ filters: { is_fuel: 1, disabled: 0 } }));
		frm.set_query("warehouse", () => ({ filters: { company: frm.doc.company, is_group: 0 } }));
		frm.set_query("expense_account", () => ({
			filters: { company: frm.doc.company, root_type: "Expense", is_group: 0 },
		}));
		frm.set_query("asset", () => ({ filters: { company: frm.doc.company } }));
	},
});
