import frappe
from frappe import _
from frappe.model.document import Document

PROFILE_DOCTYPES = ("IE Faculty", "IE Staff")


class IEProfile(Document):
	"""Shared behaviour of IE Faculty and IE Staff.

	The profile is the source of a person's names, IE code and designation. Saving it copies them
	to the linked Employee (Thai names into first/last name, the code into `employee_number`, and
	the subclass's `designation`: Faculty or Staff).
	"""

	designation: str  # set by each subclass

	def before_insert(self):
		# The record is named after the code before `validate` runs, so normalise it here first.
		self.normalize_code()

	def normalize_code(self):
		self.ie_code = (self.ie_code or "").strip().upper()

	def validate(self):
		self.normalize_code()
		self.full_name_th = join(self.firstname_th, self.lastname_th)
		self.full_name_en = join(self.firstname_en, self.lastname_en)
		self.validate_not_in_other_profile()

	def validate_not_in_other_profile(self):
		other = next(d for d in PROFILE_DOCTYPES if d != self.doctype)
		if frappe.db.exists(other, self.ie_code):
			frappe.throw(_("IE Code {0} is already used by {1}").format(self.ie_code, other))
		if self.employee and (name := frappe.db.get_value(other, {"employee": self.employee})):
			frappe.throw(_("Employee {0} is already linked to {1} {2}").format(self.employee, other, name))

	def on_update(self):
		self.sync_employee()

	def sync_employee(self):
		if not self.employee:
			return

		employee = frappe.get_doc("Employee", self.employee)
		values = {
			"first_name": self.firstname_th,
			"middle_name": None,
			"last_name": self.lastname_th,
			"employee_number": self.ie_code,
			"designation": self.designation,
		}
		if all(employee.get(field) == value for field, value in values.items()):
			return

		employee.update(values)
		# The profile is the source of these fields, so whoever may edit the profile may sync them.
		employee.save(ignore_permissions=True)


def join(*parts: str | None) -> str:
	return " ".join(p.strip() for p in parts if p and p.strip())
