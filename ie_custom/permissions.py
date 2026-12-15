import frappe


def has_app_permission() -> bool:
	"""Show the IE Custom tile to users who can read the faculty list or manage the site."""
	return bool(frappe.has_permission("IE Faculty", "read") or "System Manager" in frappe.get_roles())
