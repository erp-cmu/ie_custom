app_name = "ie_custom"
app_title = "IE Custom"
app_publisher = "IE"
app_description = "General IE customizations to ERPNext and HR"
app_email = "ie@cmu.com"
app_license = "mit"

# Apps
# ------------------

required_apps = ["erpnext"]

# Each item in the list will be shown as an app in the apps page
# The v16 desk shows one tile per app (only the first entry is read); the route names the sidebar first.
add_to_apps_screen = [
	{
		"name": "ie_custom",
		"logo": "/assets/ie_custom/ie_custom_logo.svg",
		"title": "IE Custom",
		"route": "/desk/ie-custom/ie-faculty",
		"has_permission": "ie_custom.permissions.has_app_permission",
	},
]

# add_to_apps_screen = [
# 	{
# 		"name": "ie_custom",
# 		"logo": "/assets/ie_custom/logo.png",
# 		"title": "IE Custom",
# 		"route": "/ie_custom",
# 		"has_permission": "ie_custom.api.permission.has_app_permission",
# 	}
# ]

# The dock, the rail down the left of the desk, is a document rather than a hook. Author it in
# Manage Dock on a developer-mode site and press Export to App, and it is written to
# `ie_custom/dock/ie_custom/ie_custom.json` for git to carry. An app that ships none has no
# rail: its sidebar gets a switcher in the header instead.
#
# A companion app, one that extends a host app rather than standing on its own, says so with
# `mount_on` on that same record, and its entries are appended to the host's rail. Mounting keeps
# the companion off the apps screen, so it takes precedence over any add_to_apps_screen above.

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/ie_custom/css/ie_custom.css"
# app_include_js = "/assets/ie_custom/js/ie_custom.js"

# include js, css files in header of web template
# web_include_css = "/assets/ie_custom/css/ie_custom.css"
# web_include_js = "/assets/ie_custom/js/ie_custom.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "ie_custom/public/scss/website"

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
# app_include_icons = "ie_custom/public/icons.svg"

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
# 	"methods": "ie_custom.utils.jinja_methods",
# 	"filters": "ie_custom.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "ie_custom.install.before_install"
after_install = "ie_custom.ie_people.setup.after_install"

# Uninstallation
# ------------

# before_uninstall = "ie_custom.uninstall.before_uninstall"
# after_uninstall = "ie_custom.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "ie_custom.utils.before_app_install"
# after_app_install = "ie_custom.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "ie_custom.utils.before_app_uninstall"
# after_app_uninstall = "ie_custom.utils.after_app_uninstall"

# Build
# ------------------
# To hook into the build process

# after_build = "ie_custom.build.after_build"

# To hook into the build process of other apps
# The list of apps being built is passed as an argument

# after_app_build = "ie_custom.build.after_app_build"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "ie_custom.notifications.get_notification_config"

# Awesome Bar
# -----------
# Extra search results: list of dicts with label, description, route, index.
# route: ["List", "ToDo"], "/desk/docs/some/page", or "https://example.com"
# awesomebar_search = ["ie_custom.search.awesomebar_results"]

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

doc_events = {
	"Employee": {
		"validate": "ie_custom.ie_people.employee.validate",
	},
}

# Scheduled Tasks
# ---------------

# Site-wide PDF compression of attachments (see ie_custom/pdf_compress.py)
scheduler_events = {
	"daily_long": ["ie_custom.pdf_compress.run"],
}

# scheduler_events = {
# 	"all": [
# 		"ie_custom.tasks.all"
# 	],
# 	"daily": [
# 		"ie_custom.tasks.daily"
# 	],
# 	"hourly": [
# 		"ie_custom.tasks.hourly"
# 	],
# 	"weekly": [
# 		"ie_custom.tasks.weekly"
# 	],
# 	"monthly": [
# 		"ie_custom.tasks.monthly"
# 	],
# }

# Testing
# -------

# before_tests = "ie_custom.install.before_tests"

# Extend DocType Class
# ------------------------------
#
# Specify custom mixins to extend the standard doctype controller.
# extend_doctype_class = {
# 	"Task": "ie_custom.custom.task.CustomTaskMixin"
# }

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "ie_custom.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "ie_custom.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["ie_custom.utils.before_request"]
# after_request = ["ie_custom.utils.after_request"]

# Job Events
# ----------
# before_job = ["ie_custom.utils.before_job"]
# after_job = ["ie_custom.utils.after_job"]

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
# 	"ie_custom.auth.validate"
# ]

# on_social_login = "ie_custom.auth.on_social_login"

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }

# Translation
# ------------
# List of apps whose translatable strings should be excluded from this app's translations.
# ignore_translatable_strings_from = []


# Role Profiles "IE HR" and "IE System Admin", imported on migrate from fixtures/. Other apps ship
# their own: "IE Travel Admin" (ie_travel), "IE Curriculum Admin" (ie_edu).
fixtures = [{"dt": "Role Profile", "filters": [["name", "in", ["IE HR", "IE System Admin"]]]}]
