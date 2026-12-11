frappe.ui.form.on("Immature Cost Capitalisation", {
	onload(frm) {
		// Amend copies the cancelled journal entry link; this amendment posts its own.
		if (frm.is_new() && frm.doc.amended_from) frm.set_value("journal_entry", null);
	},
});
