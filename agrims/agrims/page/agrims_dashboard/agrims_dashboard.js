frappe.pages["agrims-dashboard"].on_page_load = (wrapper) => {
	const page = frappe.ui.make_app_page({
		parent: wrapper,
		title: __("Agrims Dashboard"),
		single_column: true,
	});
	new AgrimsDashboard(page);
};

class AgrimsDashboard {
	constructor(page) {
		this.page = page;
		this.body = $('<div class="agrims-dashboard"></div>').appendTo(page.main);
		this.make_filters();
		this.refresh();
	}

	make_filters() {
		const refresh = () => this.refresh();
		const field = (df) => this.page.add_field({ ...df, change: refresh });
		this.dashboard = field({
			fieldname: "dashboard",
			label: __("Dashboard"),
			fieldtype: "Select",
			options: ["Director", "Finance", "Estate Manager", "HR", "QC", "Sales/Export"],
			default: "Director",
		});
		this.filters = [
			field({
				fieldname: "company",
				label: __("Company"),
				fieldtype: "Link",
				options: "Company",
				default: frappe.defaults.get_user_default("Company"),
			}),
			field({ fieldname: "crop", label: __("Crop"), fieldtype: "Link", options: "Crop" }),
			field({
				fieldname: "estate",
				label: __("Estate"),
				fieldtype: "Link",
				options: "Estate",
			}),
			field({
				fieldname: "from_date",
				label: __("From Date"),
				fieldtype: "Date",
				default: frappe.datetime.year_start(),
			}),
			field({
				fieldname: "to_date",
				label: __("To Date"),
				fieldtype: "Date",
				default: frappe.datetime.year_end(),
			}),
		];
	}

	get_filters() {
		return Object.fromEntries(this.filters.map((f) => [f.df.fieldname, f.get_value()]));
	}

	refresh() {
		const filters = this.get_filters();
		if (!filters.company || !filters.from_date || !filters.to_date) return;
		frappe
			.xcall("agrims.dashboard.get_dashboard", {
				dashboard: this.dashboard.get_value(),
				filters,
			})
			.then((data) => this.render(data));
	}

	render({ cards, charts }) {
		this.body.empty();
		const card_row = $('<div class="row"></div>').appendTo(this.body);
		cards.forEach((card) => card_row.append(this.make_card(card)));
		const chart_row = $('<div class="row"></div>').appendTo(this.body);
		charts.forEach((chart) => this.make_chart(chart, chart_row));
		if (!cards.length && !charts.length) {
			this.body.html(`<p class="text-muted">${__("Nothing to show for your roles.")}</p>`);
		}
	}

	make_card(card) {
		const value = frappe.format(card.value, { fieldtype: card.fieldtype }, { inline: true });
		return $(`<div class="col-md-4 col-sm-6 mb-3">
			<div class="frappe-card p-3">
				<div class="text-muted small">${frappe.utils.escape_html(card.label)}</div>
				<div class="h4 mt-2 mb-0">${value}</div>
			</div>
		</div>`);
	}

	make_chart(chart, row) {
		const column = $(`<div class="col-md-6 mb-3">
			<div class="frappe-card p-3">
				<div class="font-weight-bold mb-2">${frappe.utils.escape_html(chart.title)}</div>
				<div class="chart-area"></div>
			</div>
		</div>`).appendTo(row);
		if (!chart.labels.length) {
			column.find(".chart-area").html(`<p class="text-muted">${__("No data")}</p>`);
			return;
		}
		new frappe.Chart(column.find(".chart-area")[0], {
			type: chart.type,
			height: 240,
			data: { labels: chart.labels, datasets: [{ values: chart.values }] },
		});
	}
}
