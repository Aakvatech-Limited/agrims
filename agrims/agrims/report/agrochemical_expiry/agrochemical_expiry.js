frappe.query_reports["Agrochemical Expiry"] = {
	filters: [
		{
			fieldname: "item",
			label: __("Item"),
			fieldtype: "Link",
			options: "Item",
			get_query: () => ({ filters: { is_agrochemical: 1 } }),
		},
		{
			fieldname: "within_days",
			label: __("Expiring Within Days"),
			fieldtype: "Int",
			description: __(
				"Leave empty for every batch in stock; negative days mean already expired."
			),
		},
	],
	formatter(value, row, column, data, default_formatter) {
		value = default_formatter(value, row, column, data);
		if (column.fieldname === "days_to_expiry" && data && data.days_to_expiry !== null) {
			const colour =
				data.days_to_expiry < 0 ? "red" : data.days_to_expiry <= 30 ? "orange" : null;
			if (colour) value = `<span style="color: var(--${colour}-600)">${value}</span>`;
		}
		return value;
	},
};
