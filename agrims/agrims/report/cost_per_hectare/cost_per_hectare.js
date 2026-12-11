frappe.query_reports["Cost per Hectare"] = {
	filters: [
		{
			fieldname: "company",
			label: __("Company"),
			fieldtype: "Link",
			options: "Company",
			default: frappe.defaults.get_user_default("Company"),
			reqd: 1,
		},
		{
			fieldname: "from_date",
			label: __("From Date"),
			fieldtype: "Date",
			default: frappe.datetime.year_start(),
			reqd: 1,
		},
		{
			fieldname: "to_date",
			label: __("To Date"),
			fieldtype: "Date",
			default: frappe.datetime.year_end(),
			reqd: 1,
		},
		{ fieldname: "crop", label: __("Crop"), fieldtype: "Link", options: "Crop" },
		{ fieldname: "estate", label: __("Estate"), fieldtype: "Link", options: "Estate" },
		{ fieldname: "block", label: __("Block"), fieldtype: "Link", options: "Block" },
		{
			fieldname: "field_activity",
			label: __("Activity"),
			fieldtype: "Link",
			options: "Field Activity",
		},
		{
			fieldname: "group_by",
			label: __("Group By"),
			fieldtype: "Select",
			options: ["Block", "Estate", "Crop", "Activity", "Month"],
			default: "Block",
		},
	],
};
