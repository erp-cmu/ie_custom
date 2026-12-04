"""Employee hooks: the internal (company) email is always the person's @cmu.ac.th address.

Public emails live on IE Faculty / IE Staff and are each person's choice; this is the address used
for the login account and for HR mail.
"""

import frappe
from frappe import _

CMU_DOMAIN = "@cmu.ac.th"


def validate(doc, method=None):
	# Check only a new or changed value: older records may still hold a non-CMU address, and
	# unrelated saves (name sync from IE Faculty / IE Staff, HR edits) must not fail on it.
	if not doc.company_email or not doc.has_value_changed("company_email"):
		return
	doc.company_email = doc.company_email.strip().lower()
	if not doc.company_email.endswith(CMU_DOMAIN):
		frappe.throw(
			_("Company Email must be a {0} address. Put other addresses in Personal Email.").format(CMU_DOMAIN),
			title=_("Invalid Company Email"),
		)
