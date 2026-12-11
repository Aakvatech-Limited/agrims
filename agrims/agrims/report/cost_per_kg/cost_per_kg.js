frappe.query_reports["Cost per Kg"] = {
	filters: [
		{
			fieldname: "company",
			label: __("Company"),
			fieldtype: "Link",
			options: "Company",
			default: frappe.defaults.get_user_default("Company"),
			reqd: 1,
		},
		{ fieldname: "crop", label: __("Crop"), fieldtype: "Link", options: "Crop", reqd: 1 },
		{
			fieldname: "crop_year",
			label: __("Crop Year"),
			fieldtype: "Data",
			default: String(new Date().getFullYear()),
			description: __("For example 2026, or 2026-2027 when the crop year starts mid-year."),
			reqd: 1,
		},
		{ fieldname: "estate", label: __("Estate"), fieldtype: "Link", options: "Estate" },
	],
};
