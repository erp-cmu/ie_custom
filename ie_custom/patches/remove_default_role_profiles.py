"""Delete the Role Profiles the ERPNext setup wizard created and nobody uses.

The IE apps ship their own profiles (IE System Admin, IE HR, IE Travel Admin, IE Curriculum Admin).
A default profile that is assigned to a user is kept.
"""

import frappe

DEFAULTS = ("Inventory", "Manufacturing", "Accounts", "Sales", "Purchase", "HR")


def execute():
	for name in DEFAULTS:
		if not frappe.db.exists("Role Profile", name):
			continue
		if frappe.db.exists("User Role Profile", {"role_profile": name}):
			print(f"Role Profile {name!r} is assigned to a user; kept")
			continue
		frappe.delete_doc("Role Profile", name, ignore_permissions=True)
