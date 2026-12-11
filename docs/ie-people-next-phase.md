# IE People: status and next phase

This note is for the people and agents who continue the IE People work. It records what is
done, what production still needs, and the open decisions for the next phase (user accounts and
permissions).

## Background

Faculty and staff data came from the old department WordPress site. It now lives in the
**IE People** module of this app:

| DocType | Purpose |
|---|---|
| IE Faculty | Public faculty profile, linked 1:1 to Employee. Named by `ie_code` (e.g. `NR`). |
| IE Staff | Public staff profile, linked 1:1 to Employee. Named by `ie_code`. |
| IE Research Area | Tag for faculty research areas (`IE Faculty Research Area` child table). |
| IE Phone, IE Faculty Education | Child tables. |

Rules that are already in the code:

- The profile owns the names. On save, `ie_people/profile.py` copies the Thai first and last name
  and `ie_code` (as `employee_number`) to the linked Employee. The sync is one-way.
- Employee designation is only **Faculty** or **Staff**, set by the profile on save. Faculty rank
  is in `IE Faculty.academic_rank`. A staff member's official CMU position title
  (e.g. นักจัดการงานทั่วไป) is in `IE Staff.official_position_th` (internal, not in the API).
- The three profile emails (`primary_email`, `secondary_email`, `additional_email`) are public.
  Each person decides what to show. They are not used for login.
- The internal email is `Employee.company_email`. It must be the person's `@cmu.ac.th` address
  (`ie_people/employee.py`, Employee `validate` hook). Login accounts use this address.
- The department website (Astro) reads data only through `ie_custom.api.website.get_people`,
  with a token of a user that has the **IE Website Reader** role. Profile photos and CVs are
  private files; the worker downloads them with the same token. There is no public URL.
- Only profiles with `display_website = 1` are returned by the API.

## Done (on the development copy, ic2)

1. IE People doctypes, permissions, and the website API.
2. Import of 37 faculty and 12 staff, with photos, CVs, education, phones, and research areas.
   Two new Employees (PJ, PN) were created. AP has a profile with `display_website = 0`.
3. All 49 Employees have a `@cmu.ac.th` Company Email, and Preferred Contact Email is set to
   Company Email.
4. Four old login accounts on `@eng.cmu.ac.th` / `@step.cmu.ac.th` addresses were renamed to
   the person's `@cmu.ac.th` address (US, WS, AC, TP). TK's Employee is linked to their existing
   account.

## Production rollout (not done yet)

The import scripts and their data are outside the repository, in `<bench>/ie_people_import/`
on the development machine. The folder is self-contained (WordPress tables, CVs, photos, CMU email
sheet) and has its own README. It holds personal data: copy it to the server, do not commit it.

1. Back up the production site: `bench --site <site> backup --with-files`.
2. Pull this app and run `bench --site <site> migrate`. The `create_ie_people_roles` patch
   creates the IE Website Reader role.
3. From `<bench>/sites`, as the bench user:
   `../env/bin/python -I <dir>/import_people.py <site>`
4. `../env/bin/python -I <dir>/set_cmu_emails.py <site>` is a dry run. Read the output, then run
   it again with `--commit`. Users renamed by this script must log in with their new address (the
   password does not change).
5. Create the website worker account: a **Website User** with only the IE Website Reader role.
   Generate its API key and secret, and give them to the website worker as
   `Authorization: token <key>:<secret>`.
6. Test: `GET /api/method/ie_custom.api.website.get_people` with the token returns data;
   without the token it returns 403.

All scripts are safe to run again.

## Next phase: user accounts and minimal permissions

### Decisions needed

1. **Login method.** Password login, or CMU Microsoft (Entra ID / Office 365) single sign-on
   through a Frappe Social Login Key. With SSO, accounts need no ERPNext password, and the
   `@cmu.ac.th` Company Email matches the Microsoft account.
2. **What faculty can do.** Suggested: Employee Self Service, and create and read their own travel
   projects and related records.
3. **What staff can do.** Suggested: as faculty, plus the roles for the travel process.
   Decide who approves travel, and who makes the journal entries.
4. **Profile self-service.** Can each person edit their own IE Faculty / IE Staff profile
   (phones, links, research areas, CV, public emails), or does HR maintain all of it?
   If self-service: add a permission rule limited to the record whose Employee has
   `user_id` = the session user, and limit which fields they can change.
5. **Existing accounts.** 10 non-admin accounts have every role, including System Manager.
   Reduce them to the new role profiles. Decide who keeps System Manager.
6. **Shared account.** A shared `faculty@cmu.ac.th` account exists. Keep, disable, or delete.

### Work, after the decisions

1. Create a **Role Profile** for faculty and one for staff, and a **Module Profile** for each
   so that people see only the modules they use. Put these in this app as fixtures or create
   them in a patch, so production gets the same set.
2. Create a User for each Employee without one: email = `Employee.company_email`, the role
   profile and module profile for faculty or staff, `send_welcome_email` as decided in
   decision 1. Link `Employee.user_id`. Write this as a script that is safe to run again, like
   `set_cmu_emails.py`.
3. Reduce the roles of the existing all-roles accounts (decision 5).
4. If profile self-service is chosen, add the permission rule and test it with a non-admin user.
5. Check the dock and sidebars as a faculty user and as a staff user. Remove what they should not
   see.
6. Test with one faculty and one staff account before you send logins to everyone.

### Notes for the implementer

- When you add a DocPerm row in a doctype JSON, set every flag explicitly. Frappe gives a new row
  with only `read: 1` the defaults write, create, delete, share and others.
- `ie_code` normalization must happen in `before_insert`: `autoname = field:ie_code` assigns the
  name before `validate`.
- Do not change login emails directly in the database. Rename the User (`frappe.rename_doc`),
  which also moves owner and modified_by on existing records.

## Other open items

- A stray custom module "Tools" shows on the Framework dock. It is similar to the
  "ERPNext Integrations (Custom)" entry that was removed with `remove_module`. Decide whether to
  remove it.
- CRM and Support are hidden on the ERPNext dock. This is for information only.
