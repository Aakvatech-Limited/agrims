frappe.ui.form.on("Crew Attendance", {
	setup(frm) {
		frm.set_query("crew", () => ({ filters: { disabled: 0 } }));
	},
	async crew(frm) {
		if (!frm.doc.crew) return;
		const crew = await frappe.db.get_doc("Crew", frm.doc.crew);
		frm.clear_table("workers");
		for (const member of crew.members) {
			frm.add_child("workers", {
				employee: member.employee,
				employee_name: member.employee_name,
			});
		}
		frm.refresh_field("workers");
	},
});
