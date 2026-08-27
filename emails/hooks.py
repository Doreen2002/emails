app_name = "emails"
app_title = "Emails"
app_publisher = "Eco2"
app_description = "automate sending of emails"
app_email = "nahomaraya8@gmail.com"
app_license = "MIT"

# emails/hooks.py

doc_events = {
}
#scheduler_events = {
#	"daily": [
#		"emails.unpaid_invoices.send_unpaid_invoices_report"
#	]
#}
#}
override_whitelisted_methods = {
    "emails.api.get_customer_contacts": "emails.api.get_customer_contacts",
    "emails.api.send_invoice_notifications": "emails.api.send_invoice_notifications",
    "emails.unpaid_invoices.send_unpaid_invoices_report": "emails.unpaid_invoices.send_unpaid_invoices_report",
    "emails.unpaid_invoices.get_unpaid_invoices": "emails.unpaid_invoices.get_unpaid_invoices",
    "emails.unpaid_invoices.generate_report_content_api": "emails.unpaid_invoices.generate_report_content_api",
    "emails.unpaid_invoices.generate_report_html_api": "emails.unpaid_invoices.generate_report_html_api",
    "emails.unpaid_invoices.create_pdf_attachment_api": "emails.unpaid_invoices.create_pdf_attachment_api",
    "emails.unpaid_invoices.send_email_api": "emails.unpaid_invoices.send_email_api",
    "emails.price_list.get_customer_sales_orders" : "emails.price_list.get_customer_sales_orders",
    "emails.order_export.export_order_to_excel" : "emails.order_export.export_order_to_excel"
}

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/emails/css/emails.css"
# app_include_js = "/assets/emails/js/emails.js"

# include js, css files in header of web template
# web_include_css = "/assets/emails/css/emails.css"
# web_include_js = "/assets/emails/js/emails.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "emails/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
# doctype_js = {"doctype" : "public/js/doctype.js"}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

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

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "emails.utils.jinja_methods",
# 	"filters": "emails.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "emails.install.before_install"
# after_install = "emails.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "emails.uninstall.before_uninstall"
# after_uninstall = "emails.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "emails.utils.before_app_install"
# after_app_install = "emails.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "emails.utils.before_app_uninstall"
# after_app_uninstall = "emails.utils.after_app_uninstall"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "emails.notifications.get_notification_config"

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

# DocType Class
# ---------------
# Override standard doctype classes

# override_doctype_class = {
# 	"ToDo": "custom_app.overrides.CustomToDo"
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

# scheduler_events = {
# 	"all": [
# 		"emails.tasks.all"
# 	],
# 	"daily": [
# 		"emails.tasks.daily"
# 	],
# 	"hourly": [
# 		"emails.tasks.hourly"
# 	],
# 	"weekly": [
# 		"emails.tasks.weekly"
# 	],
# 	"monthly": [
# 		"emails.tasks.monthly"
# 	],
# }

# Testing
# -------

# before_tests = "emails.install.before_tests"

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "emails.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "emails.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["emails.utils.before_request"]
# after_request = ["emails.utils.after_request"]

# Job Events
# ----------
# before_job = ["emails.utils.before_job"]
# after_job = ["emails.utils.after_job"]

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
# 	"emails.auth.validate"
# ]
