"""Remove what the uninstalled Education app (frappe/education) left behind.

- Roles no installed app uses: Instructor, Education Manager, Student. They are taken off every
  user first, because a role still held by a user cannot be deleted.
- Custom permissions Education added: Student on Sales Invoice, and Academics User on User and
  Customer (which let that role create and edit user accounts and customers).

Academics User itself stays: ERPNext (Department) and HRMS (Interest) still use it.
Safe to run again: everything it removes is looked up first.
"""

import frappe

EDUCATION_ROLES = ("Instructor", "Education Manager", "Student")

EDUCATION_PERMISSIONS = (
	# (doctype, role)
	("Sales Invoice", "Student"),
	("User", "Academics User"),
	("Customer", "Academics User"),
)


def execute():
	for doctype, role in EDUCATION_PERMISSIONS:
		if frappe.db.exists("Custom DocPerm", {"parent": doctype, "role": role}):
			frappe.db.delete("Custom DocPerm", {"parent": doctype, "role": role})
			frappe.clear_cache(doctype=doctype)

	roles = [role for role in EDUCATION_ROLES if frappe.db.exists("Role", role)]
	if not roles:
		return

	users = frappe.get_all(
		"Has Role",
		filters={"parenttype": "User", "role": ("in", roles)},
		pluck="parent",
		distinct=True,
	)
	frappe.db.delete("Has Role", {"parenttype": "User", "role": ("in", roles)})

	for role in roles:
		frappe.delete_doc("Role", role, ignore_permissions=True)

	for user in users:
		frappe.clear_cache(user=user)
