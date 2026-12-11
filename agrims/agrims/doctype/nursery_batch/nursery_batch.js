frappe.ui.form.on("Nursery Batch", {
	setup(frm) {
		frm.set_query("nursery_stage", "stages", () => ({
			query: "agrims.agrims.doctype.nursery_batch.nursery_batch.get_crop_nursery_stages",
			filters: { crop: frm.doc.crop },
		}));
		frm.set_query("crop_variety", () => ({ filters: { crop: frm.doc.crop } }));
		frm.set_query("seedling_item", () => ({ filters: { has_batch_no: 1 } }));
		frm.set_query("nursery_warehouse", () => ({
			filters: { company: frm.doc.company, is_group: 0 },
		}));
		for (const fieldname of ["cost_account", "planting_account"]) {
			frm.set_query(fieldname, () => ({
				filters: { company: frm.doc.company, root_type: "Expense", is_group: 0 },
			}));
		}
	},
	refresh(frm) {
		if (frm.is_new()) return;
		if (frm.doc.status === "In Progress") {
			frm.add_custom_button(__("Raise Seedlings"), () =>
				frm.call("raise_seedlings").then(() => frm.reload_doc())
			);
		}
		if (frm.doc.status === "Raised") {
			frm.add_custom_button(__("Issue Seedlings"), () => issue_seedlings(frm));
		}
	},
});

function issue_seedlings(frm) {
	frappe.prompt(
		[
			{
				fieldname: "block",
				label: __("Block"),
				fieldtype: "Link",
				options: "Block",
				reqd: 1,
				get_query: () => ({ filters: { crop: frm.doc.crop } }),
			},
			{ fieldname: "qty", label: __("Seedlings"), fieldtype: "Int", reqd: 1 },
			{
				fieldname: "purpose",
				label: __("Purpose"),
				fieldtype: "Select",
				options: ["Planting", "Gap Filling"],
				default: "Planting",
				reqd: 1,
			},
		],
		(values) =>
			frm.call("issue_seedlings", values).then((r) => {
				frappe.show_alert({
					message: __("Issued in {0}", [r.message]),
					indicator: "green",
				});
			}),
		__("Issue Seedlings"),
		__("Issue")
	);
}
