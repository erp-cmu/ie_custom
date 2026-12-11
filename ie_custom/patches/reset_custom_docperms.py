"""Reset every doctype to its standard (app) permissions.

The site had 446 Custom DocPerm rows on 72 doctypes. When a doctype has any Custom DocPerm row,
Frappe ignores its standard permissions, so later app updates no longer reach it. Most rows came
from HRMS's "Employee Self Service" user type, which no user has: each save of the user type copied
the standard permissions of ~65 doctypes to add its role. The few hand-made grants (HR roles on
Project and Task, read on Currency, Role and Email Account) are covered by the IE Role Profiles.

The user type is deleted so it cannot copy the permissions again. Its role is kept (HRMS code
names it). Grant new permissions through roles shipped by the IE apps, not Role Permission Manager.
"""

import frappe
from frappe.permissions import reset_perms

USER_TYPE = "Employee Self Service"


def execute():
	if frappe.db.exists("User Type", USER_TYPE):
		if frappe.db.exists("User", {"user_type": USER_TYPE}):
			print(f"User Type {USER_TYPE!r} is in use; kept")
		else:
			frappe.delete_doc("User Type", USER_TYPE, ignore_permissions=True)
			print(f"User Type {USER_TYPE!r} deleted")

	doctypes = frappe.get_all("Custom DocPerm", distinct=True, pluck="parent", order_by="parent")
	for doctype in doctypes:
		if frappe.db.exists("DocType", doctype):
			reset_perms(doctype)
		else:
			frappe.db.delete("Custom DocPerm", {"parent": doctype})
	if doctypes:
		print(f"Reset to standard permissions: {', '.join(doctypes)}")
	frappe.clear_cache()
