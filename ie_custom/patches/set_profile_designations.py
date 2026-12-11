"""Reduce designations to Faculty and Staff.

1. Keep each staff member's old designation (their official CMU position title, e.g.
   นักจัดการงานทั่วไป) in IE Staff.official_position_th.
2. Set every profile's Employee designation to Faculty or Staff.
3. Delete the designations nothing refers to any more (the old titles and the setup-wizard
   examples). A designation that is still linked from another record is kept and reported.
"""

import frappe

from ie_custom.ie_people.setup import DESIGNATIONS, ensure_designations

PROFILES = {"IE Faculty": "Faculty", "IE Staff": "Staff"}


def execute():
	ensure_designations()
	keep_official_positions()
	set_designations()
	delete_unused_designations()


def keep_official_positions():
	for name, employee in frappe.get_all("IE Staff", fields=["name", "employee"], as_list=True):
		old = employee and frappe.db.get_value("Employee", employee, "designation")
		if old and old not in DESIGNATIONS and not frappe.db.get_value("IE Staff", name, "official_position_th"):
			frappe.db.set_value("IE Staff", name, "official_position_th", old, update_modified=False)


def set_designations():
	for doctype, designation in PROFILES.items():
		for employee in frappe.get_all(doctype, filters={"employee": ("is", "set")}, pluck="employee"):
			frappe.db.set_value("Employee", employee, "designation", designation, update_modified=False)


def delete_unused_designations():
	for name in frappe.get_all("Designation", filters={"name": ("not in", DESIGNATIONS)}, pluck="name"):
		try:
			frappe.delete_doc("Designation", name, ignore_permissions=True)
		except frappe.LinkExistsError:
			print(f"Designation {name!r} is still linked from another record; kept")
