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

## Production rollout of the import

Steps 1–4 and the Faculty/Staff designation patch were done on production (2026-12). Steps 5–6
(the website worker account) were not confirmed.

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

## User accounts and permissions (done on ic2 and production, 2026-12-11)

Decisions:

- Login is by password for now. Microsoft (CMU) single sign-on may come later.
- Every Employee has a User (the `@cmu.ac.th` Company Email), created with no password and no
  welcome email. Faculty do not know about the system yet.
- Everyone has the **Employee** role only (HRMS self-service: their own Employee record), unless
  they have a duty below. Faculty get no other permissions until that is decided.
- Duties are Role Profiles. A user can have several. Each app ships its own as a fixture:

| Role Profile | App | Roles | Who |
|---|---|---|---|
| IE System Admin | ie_custom | System Manager | NR |
| IE HR | ie_custom | HR Manager, HR User (maintains IE Faculty / IE Staff) | NR |
| IE Travel Admin | ie_travel | Projects Manager, Projects User, Accounts User | WT, NR |
| IE Curriculum Admin | ie_edu | EDU Manager (new role, full access to EDU IE) | TK, NR |

- Every profile also has the Employee role, because ERPNext adds it to every user linked to an
  Employee, and a Role Profile sets the user's roles exactly.
- "Create User Permission" on the Employee limits a person to their own Employee record. It is off
  for NR (HR needs to see everyone).
- The shared faculty account is disabled. It was used for capstone evaluation in Sep 2026.
- The 6 default ERPNext Role Profiles were deleted (patch `remove_default_role_profiles`).
- The EDU IE, IE Capstone and IE Travel tiles show only to users who can read the app's main
  doctype (`<app>.permissions.has_app_permission`).

### Production rollout (done, 2026-12-11)

Done on production with the steps below. The old accounts that still had the WordPress display
name were renamed to the Employee's Thai name by `setup_accounts.py`. The steps are kept for
another site and for re-runs.

The changes are in four apps (ie_custom, ie_edu, ie_travel, ie_capstone_project) and one script,
`setup_accounts.py`, in the import folder. The script is not in a repository: it lists role
assignments by IE code. Copy it to `<bench>/ie_people_import/` on the server.

1. On the development machine, commit and push the four apps.
2. On the server, back up the site:
   `bench --site <site> backup --with-files`
3. Pull the four apps (`git pull` in each `<bench>/apps/<app>`, or `bench update --pull`).
4. `bench --site <site> migrate`. Look for these in the output:
   - `ie_edu.patches.create_edu_roles` (creates the EDU Manager role)
   - `ie_custom.patches.remove_default_role_profiles` (deletes the 6 default profiles; a profile
     that is assigned to a user is kept and printed)
   - the fixtures create the Role Profiles IE System Admin, IE HR, IE Travel Admin and
     IE Curriculum Admin.
5. `bench restart`, so the web workers load the new code (app tile checks, permissions).
6. From `<bench>/sites`, as the bench user (not with sudo), dry run:
   `<bench>/env/bin/python -I <bench>/ie_people_import/setup_accounts.py <site>`

   Check the output:
   - one line per Employee (49), with `NEW` for each account that is created (38 on the
     development copy);
   - a `name: '<old>' -> '<new>'` line under each old account that still has the WordPress
     display name (e.g. `ผศ.ดร.… (NR) Assistant Professor …`). It gets the Employee's Thai first
     and last name, like the new accounts (7 on the development copy: US, WS, AC, NR, TP, KP, SS);
   - NR with all four profiles and `(sees all Employees)`, WT with IE Travel Admin, TK with
     IE Curriculum Admin, everyone else with `roles=['Employee']`;
   - `disabled` for the shared faculty account;
   - `not linked to an Employee, left as is` for the shared admin account;
   - `DRY RUN, rolled back` at the end.

   Any error or an unexpected line: stop. Nothing has changed.
7. Apply: run the same command with `--commit` at the end.
8. Check that no email was sent: Email Queue (`/desk/email-queue`) has no new rows.
9. Set WT's password: User → WT's account → Password (or "Reset Password" if the site can send
   email). New accounts have no password until one is set.
10. Test in a private browser window: log in as WT and check that the apps screen shows IE Travel
    and that the travel projects open. Log in as TK and check EDU IE.

To undo: restore the backup from step 2. Running the script again is safe.

### Still open

1. **Faculty permissions**: EDU Course CI, capstone evaluation (a Capstone Evaluator role in
   ie_capstone_project), own travel projects (needs a Project-to-Employee link).
2. **Capstone**: CAP doctypes are System Manager only. Add Capstone Manager / Evaluator roles
   before the next evaluation round.
3. **More curriculum admins**: add them to `ASSIGN` in `setup_accounts.py`, or assign the
   IE Curriculum Admin profile in the User form.
4. **Test accounts** for each Role Profile, on development sites only. Use `@example.com`
   addresses: `cmu.com` is not a CMU domain, and mail to it goes to a third party.
5. **The shared admin account** (created all travel data) still has every role. Rename it (see
   "Rename the shared accounts" below), and disable it on production once WT works in the system.
6. **Accounts User** (needed for journal entries) also allows other accounting documents. If that
   is too broad, replace it with a custom role that has only Journal Entry and GL Entry.
7. **Microsoft sign-in**: needs an app registration in CMU's Microsoft tenant (CMU IT).

## Site permissions reset to standard (done on ic2, 2026-12-11; production not yet)

The site had 446 Custom DocPerm rows on 72 doctypes. A doctype with any Custom DocPerm row ignores
its standard permissions, so app updates no longer reached it. Most rows came from HRMS's
"Employee Self Service" user type, which no user has: each save copied a doctype's permissions to
add its role. The copies were stale (e.g. HR Manager missing on Additional Salary, Designation and
Salary Component; no level-1 rows on Expense Claim, so approvers could not set the approval
status). The few hand-made grants (HR roles on Project and Task) are covered by the Role Profiles.

The patch `ie_custom.patches.reset_custom_docperms` deletes all Custom DocPerm rows and the unused
user type (the role is kept; HRMS code names it). On ic2, WT, TK, NR and a faculty member kept the
same access, except that everyone can now pick a Currency in a link field (standard).

Production: back up, pull ie_custom, `bench --site <site> migrate`, `bench restart`. The migrate
output lists the doctypes that were reset. Then log in as WT and check the travel projects.

Rule from now on: do not change permissions in Role Permission Manager (it creates the copies
again). Add roles and permissions in the IE apps, shipped as fixtures or in the doctype JSON.

## Rename the shared accounts (planned, not done)

Two shared accounts get names that say what they were, so the history (Created by, Modified by)
stays readable. Do it on ic2 first, then on production.

| Now | New email | New Full Name | After |
|---|---|---|---|
| `erp_admin@cmu.com` ("Admin User") | `shared-admin-wt-ps@example.com` | Shared admin (WT / PS, 2024–2026) | Stays enabled for now (see Still open 5) |
| `faculty@cmu.ac.th` ("Faculty User") | `faculty@example.com` | Shared faculty account (capstone, Sep 2026) | Disabled (it already is) |

The shared admin account was used by WT (wimutita.p) and PS (pornsuda.s). It owns about 10,500
rows on ic2: all projects, tasks, journal entries and GL entries of IE Travel. The faculty account
was used for capstone evaluation in Sep 2026 and owns almost nothing.

Steps, in the web interface, as Administrator (or NR):

1. Back up the site: `bench --site <site> backup`.
2. User → the account → ⋯ → **Rename** (or click the title). Enter the new email. Do not tick
   Merge. Frappe updates `owner` / `modified_by` in every table, all Link fields, user settings and
   private workspaces. A large rename can run as a background job: wait until the User list shows
   the new name.
3. In the same User form, set First Name (and clear Last Name) to the new Full Name. The desk shows
   this name, not the email.
4. Faculty account: check that **Enabled** is off.
5. The rename logs the account out. The password does not change; whoever still uses the shared
   admin account logs in with the new email. `@example.com` gets no mail, so a password reset by
   email is not possible: set a password in the User form if needed.
6. Check: a travel Project and a Journal Entry show the new name under Created by; WT can still
   open the travel projects.
7. In `setup_accounts.py`, change `DISABLE = ["faculty@cmu.ac.th"]` to
   `DISABLE = ["faculty@example.com"]`. In this note, update the lines that name the old accounts.

Not changed by the rename: old text inside Version history and Comments, and the `owner` value in
a few report and chart JSON files in the ie_travel repository. Neither affects how the site works.

## Other open items

- A stray custom module "Tools" shows on the Framework dock. It is similar to the
  "ERPNext Integrations (Custom)" entry that was removed with `remove_module`. Decide whether to
  remove it.
- CRM and Support are hidden on the ERPNext dock. This is for information only.
