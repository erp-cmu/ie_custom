import frappe

WEBSITE_READER = "IE Website Reader"


def ensure_roles():
	"""Create the roles the IE People doctypes refer to.

	Run before the doctypes are synced (a pre_model_sync patch) and on install, because a doctype's
	permission rows need their roles to exist.
	"""
	if not frappe.db.exists("Role", WEBSITE_READER):
		frappe.get_doc({
			"doctype": "Role",
			"role_name": WEBSITE_READER,
			# API-only: the website worker never opens the desk
			"desk_access": 0,
		}).insert(ignore_permissions=True)


def after_install():
	ensure_roles()
