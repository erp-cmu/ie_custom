"""Employee hooks: the internal (company) email is always the person's @cmu.ac.th address.

Public emails live on IE Faculty / IE Staff and are each person's choice; this is the address used
for the login account and for HR mail.
"""

import frappe
from frappe import _

CMU_DOMAIN = "@cmu.ac.th"


def validate(doc, method=None):
	if not doc.company_email:
		return
	doc.company_email = doc.company_email.strip().lower()
	if not doc.company_email.endswith(CMU_DOMAIN):
		frappe.throw(
			_("Company Email must be a {0} address. Put other addresses in Personal Email.").format(CMU_DOMAIN),
			title=_("Invalid Company Email"),
		)
