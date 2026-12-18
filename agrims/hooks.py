app_name = "agrims"
app_title = "Agrims"
app_publisher = "Aakvatech Limited"
app_description = "Agricultural and Agro-Processing Management System for Frappe and ERPNext"
app_email = "info@aakvatech.com"
app_license = "mit"

# Apps
# ------------------

required_apps = ["erpnext", "hrms"]

website_route_rules = [
	{"from_route": "/field-capture/<path:app_path>", "to_route": "field-capture"},
]

add_to_apps_screen = [
	{
		"name": "agrims",
		"logo": "/assets/agrims/images/agrims.svg",
		"title": "Agrims",
		"route": "/desk/agrims",
	}
]

# The dock, the rail down the left of the desk, is a document rather than a hook. Author it in
# Manage Dock on a developer-mode site and press Export to App, and it is written to
# `agrims/dock/agrims/agrims.json` for git to carry. An app that ships none has no
# rail: its sidebar gets a switcher in the header instead.
#
# A companion app, one that extends a host app rather than standing on its own, says so with
# `mount_on` on that same record, and its entries are appended to the host's rail. Mounting keeps
# the companion off the apps screen, so it takes precedence over any add_to_apps_screen above.

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/agrims/css/agrims.css"
# app_include_js = "/assets/agrims/js/agrims.js"

# include js, css files in header of web template
# web_include_css = "/assets/agrims/css/agrims.css"
# web_include_js = "/assets/agrims/js/agrims.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "agrims/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
# doctype_js = {"doctype" : "public/js/doctype.js"}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_kanban_js = {"doctype" : "public/js/doctype_kanban.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "agrims/public/icons.svg"

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
# 	"Role": "home_page"
# }

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# automatically load and sync documents of this doctype from downstream apps
# importable_doctypes = [doctype_1]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "agrims.utils.jinja_methods",
# 	"filters": "agrims.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "agrims.install.before_install"
# after_install = "agrims.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "agrims.uninstall.before_uninstall"
# after_uninstall = "agrims.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "agrims.utils.before_app_install"
# after_app_install = "agrims.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "agrims.utils.before_app_uninstall"
# after_app_uninstall = "agrims.utils.after_app_uninstall"

# Build
# ------------------
# To hook into the build process

# after_build = "agrims.build.after_build"

# To hook into the build process of other apps
# The list of apps being built is passed as an argument

# after_app_build = "agrims.build.after_app_build"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "agrims.notifications.get_notification_config"

# Awesome Bar
# -----------
# Extra search results: list of dicts with label, description, route, index.
# route: ["List", "ToDo"], "/desk/docs/some/page", or "https://example.com"
# awesomebar_search = ["agrims.search.awesomebar_results"]

# Permissions
# -----------
# Permissions evaluated in scripted ways

# permission_query_conditions = {
# 	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
#
# has_permission = {
# 	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

# Document Events
# ---------------
# Hook on document methods and events

# doc_events = {
# 	"*": {
# 		"on_update": "method",
# 		"on_cancel": "method",
# 		"on_trash": "method"
# 	}
# }

# Scheduled Tasks
# ---------------

scheduler_events = {"daily": ["agrims.agrims.doctype.block.block.mature_blocks"]}

# scheduler_events = {
# 	"all": [
# 		"agrims.tasks.all"
# 	],
# 	"daily": [
# 		"agrims.tasks.daily"
# 	],
# 	"hourly": [
# 		"agrims.tasks.hourly"
# 	],
# 	"weekly": [
# 		"agrims.tasks.weekly"
# 	],
# 	"monthly": [
# 		"agrims.tasks.monthly"
# 	],
# }

# Testing
# -------

# before_tests = "agrims.install.before_tests"

# Extend DocType Class
# ------------------------------
#
# Specify custom mixins to extend the standard doctype controller.
# extend_doctype_class = {
# 	"Task": "agrims.custom.task.CustomTaskMixin"
# }

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "agrims.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "agrims.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["agrims.utils.before_request"]
# after_request = ["agrims.utils.after_request"]

# Job Events
# ----------
# before_job = ["agrims.utils.before_job"]
# after_job = ["agrims.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
# 	{
# 		"doctype": "{doctype_1}",
# 		"filter_by": "{filter_by}",
# 		"redact_fields": ["{field_1}", "{field_2}"],
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_2}",
# 		"filter_by": "{filter_by}",
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_3}",
# 		"strict": False,
# 	},
# 	{
# 		"doctype": "{doctype_4}"
# 	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
# 	"agrims.auth.validate"
# ]

# on_social_login = "agrims.auth.on_social_login"

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }

# Translation
# ------------
# List of apps whose translatable strings should be excluded from this app's translations.
# ignore_translatable_strings_from = []

doctype_list_js = {
	"Custom Field": "patches/custom_field.js",
	"Property Setter": "patches/property_setter.js",
}

after_install = "agrims.install.after_install"

after_migrate = "agrims.install.after_migrate"

doc_events = {
	"*": {
		"validate": "agrims.dimensions.set_estate_and_field_from_block",
	},
	"Employee": {
		"validate": "agrims.employee.validate_duplicate_registration",
	},
	"Item": {
		"validate": "agrims.item.validate_agrochemical",
	},
	"Quality Inspection": {
		"on_submit": "agrims.quality_inspection.update_harvest_lot",
		"on_cancel": "agrims.quality_inspection.update_harvest_lot",
	},
}
