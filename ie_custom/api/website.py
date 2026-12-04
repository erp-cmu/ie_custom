"""Read-only API for the department website's cache worker.

Auth: Frappe API token of a user with the "IE Website Reader" role:
	Authorization: token <api_key>:<api_secret>

	GET /api/method/ie_custom.api.website.get_people

Files (profile_image, cv_file) are private. Download them with the same header from the URL
given, e.g. GET /private/files/NR-CV.pdf; Frappe allows it because the reader may read the profile
the file is attached to.
"""

import frappe

from ie_custom.ie_people.setup import WEBSITE_READER

# Only these leave the system: no Employee link, no owner/creation or other internal columns.
FACULTY_FIELDS = (
	"ie_code", "academic_rank", "is_phd",
	"firstname_th", "lastname_th", "full_name_th",
	"firstname_en", "lastname_en", "full_name_en", "name_suffix_en",
	"primary_email", "secondary_email", "additional_email",
	"admin_position_th", "admin_position_en",
	"link_research_gate", "link_google_scholar", "link_linkedin", "link_personal_homepage",
	"profile_image", "cv_file", "display_order", "modified",
)
STAFF_FIELDS = (
	"ie_code", "title_th", "title_en",
	"firstname_th", "lastname_th", "full_name_th",
	"firstname_en", "lastname_en", "full_name_en",
	"primary_email", "secondary_email", "additional_email",
	"position_th", "position_en",
	"profile_image", "display_order", "modified",
)
PHONE_FIELDS = ("phone_th", "phone_en")
EDUCATION_FIELDS = (
	"degree_abbre_th", "degree_th", "degree_abbre_en", "degree_en",
	"year_graduated_th", "year_graduated_en",
	"institution_th", "institution_en", "field_th", "field_en",
)


@frappe.whitelist(methods=["GET"])
def get_people() -> dict:
	frappe.only_for((WEBSITE_READER, "System Manager"))

	faculty = [_faculty(doc) for doc in _profiles("IE Faculty")]
	staff = [_staff(doc) for doc in _profiles("IE Staff")]
	areas = frappe.get_list("IE Research Area", fields=["area_name", "slug"], order_by="area_name asc")

	modified = [p["modified"] for p in faculty + staff]
	return {
		"faculty": faculty,
		"staff": staff,
		"research_areas": areas,
		# lets the worker skip a rebuild when nothing changed
		"last_modified": max(modified) if modified else None,
	}


def _profiles(doctype: str):
	names = frappe.get_list(
		doctype,
		filters={"display_website": 1},
		order_by="display_order asc, ie_code asc",
		pluck="name",
	)
	for name in names:
		doc = frappe.get_doc(doctype, name)
		doc.check_permission("read")
		yield doc


def _pick(doc, fields) -> dict:
	return {f: doc.get(f) for f in fields}


def _faculty(doc) -> dict:
	return {
		**_pick(doc, FACULTY_FIELDS),
		"phones": [_pick(r, PHONE_FIELDS) for r in doc.phones],
		"education": [_pick(r, EDUCATION_FIELDS) for r in doc.education],
		"research_areas": [r.research_area for r in doc.research_areas],
	}


def _staff(doc) -> dict:
	return {
		**_pick(doc, STAFF_FIELDS),
		"phones": [_pick(r, PHONE_FIELDS) for r in doc.phones],
	}
