# Work summary, 2026-12: IE People, user accounts and permissions

This note is for the people and agents who continue this work. It records what was done in
December 2026, the decisions behind it, and the steps to repeat it on another site. Open issues
and unfinished tasks are in [todo.md](todo.md).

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

## Development copy (ic2) is a clone of production (2026-12-11)

On 2026-12-11 the local site ic2 was replaced with a copy of the production database and files,
for further development. The copy was made after all of the production work below (last change on
production: about 21:00). No patch was pending, so ic2 is the same as production. The database of
the development copy from before the clone is kept in
`sites/ic2/private/backups/20261211_171239-ic2-database.sql.gz`.

State of production (and ic2) at the clone:

| Item | State |
|---|---|
| IE People import (49 Employees), `@cmu.ac.th` Company Emails, Faculty/Staff designations | Done |
| Role Profiles (4 IE profiles; default ones deleted), EDU Manager role | Done |
| User accounts (`setup_accounts.py`): 53 users, 50 enabled | Done |
| Shared accounts renamed and disabled | Done |
| Custom DocPerm reset (0 rows left) | Done |
| Website worker account (IE Website Reader) | **Not done**: no user has the role (see [todo.md](todo.md)) |

Sections below that say "ic2 not yet" or "production not yet" were written before the clone. All
of that work is now on both sites.

## Done (on the development copy, before the clone)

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
(the website worker account) are not done: at the clone on 2026-12-11 no user had the
IE Website Reader role. They are listed in [todo.md](todo.md).

The import scripts and their data are outside the repository, in `~/ie_people_import/`
(the bench user's home folder) on the development machine. The folder is self-contained (WordPress tables, CVs, photos, CMU email
sheet) and has its own README. It holds personal data: copy it to the server, do not commit it.

1. Back up the production site: `bench --site <site> backup --with-files`.
2. Pull this app and run `bench --site <site> migrate`. The `create_ie_people_roles` patch
   creates the IE Website Reader role.
3. From `<bench>/sites`, as the bench user:
   `../env/bin/python -I ~/ie_people_import/import_people.py <site>`
4. `../env/bin/python -I ~/ie_people_import/set_cmu_emails.py <site>` is a dry run. Read the output, then run
   it again with `--commit`. Users renamed by this script must log in with their new address (the
   password does not change).
5. Create the website worker account: a **Website User** with only the IE Website Reader role.
   Generate its API key and secret, and give them to the website worker as
   `Authorization: token <key>:<secret>`.
6. Test: `GET /api/method/ie_custom.api.website.get_people` with the token returns data;
   without the token it returns 403.

All scripts are safe to run again.

## User accounts and permissions (done, 2026-12-11)

Decisions:

- Login is by password. There is no plan for Microsoft (CMU) single sign-on: password login is
  enough for internal use.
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
- The shared faculty account (`shared-faculty@example.com`) is disabled. It was used for capstone
  evaluation in Sep 2026.
- The 6 default ERPNext Role Profiles were deleted (patch `remove_default_role_profiles`).
- The EDU IE, IE Capstone and IE Travel tiles show only to users who can read the app's main
  doctype (`<app>.permissions.has_app_permission`).

### Production rollout (done, 2026-12-11)

Done on production with the steps below. The old accounts that still had the WordPress display
name were renamed to the Employee's Thai name by `setup_accounts.py`. The steps are kept for
another site and for re-runs.

The changes are in four apps (ie_custom, ie_edu, ie_travel, ie_capstone_project) and one script,
`setup_accounts.py`, in the import folder. The script is not in a repository: it lists role
assignments by IE code. Copy it to `~/ie_people_import/` on the server.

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
   `<bench>/env/bin/python -I ~/ie_people_import/setup_accounts.py <site>`

   Check the output:
   - one line per Employee (49), with `NEW` for each account that is created (38 on the
     development copy);
   - a `name: '<old>' -> '<new>'` line under each old account that still has the WordPress
     display name (e.g. `ผศ.ดร.… (NR) Assistant Professor …`). It gets the Employee's Thai first
     and last name, like the new accounts (7 on the development copy: US, WS, AC, NR, TP, KP, SS);
   - NR with all four profiles and `(sees all Employees)`, WT with IE Travel Admin, TK with
     IE Curriculum Admin, everyone else with `roles=['Employee']`;
   - `disabled` for the shared faculty account;
   - `not linked to an Employee, left as is` for any other enabled account (the shared admin
     account at the time of the rollout; it is now disabled, so it is no longer listed);
   - `DRY RUN, rolled back` at the end.

   Any error or an unexpected line: stop. Nothing has changed.
7. Apply: run the same command with `--commit` at the end.
8. Check that no email was sent: Email Queue (`/desk/email-queue`) has no new rows.
9. Set WT's password: User → WT's account → Password (or "Reset Password" if the site can send
   email). New accounts have no password until one is set.
10. Test in a private browser window: log in as WT and check that the apps screen shows IE Travel
    and that the travel projects open. Log in as TK and check EDU IE.

To undo: restore the backup from step 2. Running the script again is safe.

## Site permissions reset to standard (done, 2026-12-11)

The patch ran on production on 2026-12-11 (17:16) and came to ic2 with the clone.

The site had 446 Custom DocPerm rows on 72 doctypes. A doctype with any Custom DocPerm row ignores
its standard permissions, so app updates no longer reached it. Most rows came from HRMS's
"Employee Self Service" user type, which no user has: each save copied a doctype's permissions to
add its role. The copies were stale (e.g. HR Manager missing on Additional Salary, Designation and
Salary Component; no level-1 rows on Expense Claim, so approvers could not set the approval
status). The few hand-made grants (HR roles on Project and Task) are covered by the Role Profiles.

The patch `ie_custom.patches.reset_custom_docperms` deletes all Custom DocPerm rows and the unused
user type (the role is kept; HRMS code names it). On ic2, WT, TK, NR and a faculty member kept the
same access, except that everyone can now pick a Currency in a link field (standard).

For another site: back up, pull ie_custom, `bench --site <site> migrate`, `bench restart`. The
migrate output lists the doctypes that were reset. Then log in as WT and check the travel projects.

Rule from now on: do not change permissions in Role Permission Manager (it creates the copies
again). Add roles and permissions in the IE apps, shipped as fixtures or in the doctype JSON.

## Shared accounts renamed and disabled (done, 2026-12-11)

Two shared accounts were renamed in the web interface (User → Rename, then Full Name), so the
history (Created by, Modified by) says what they were, and then disabled. Nobody logs in with a
shared account any more. The shared admin account still has every role: if it is ever enabled
again, remove the roles first.

| Old email | New email | New Full Name | State |
|---|---|---|---|
| `erp_admin@cmu.com` ("Admin User") | `shared-admin-wt-ps@example.com` | Shared Admin (WT / PS, 2024–2026) | Disabled |
| `faculty@cmu.ac.th` ("Faculty User") | `shared-faculty@example.com` | Shared Faculty (2026) | Disabled |

- The shared admin account was used by WT (wimutita.p) and PS (pornsuda.s). It created all
  IE Travel data (projects, tasks, journal entries, GL entries: about 10,500 rows). The faculty
  account was used for capstone evaluation in Sep 2026.
- The rename updated `owner` / `modified_by` in every table and all Link fields. Old text inside
  Version history and Comments, and the `owner` value in a few report and chart JSON files in the
  ie_travel repository, still show the old emails. Neither affects how the site works.
- `@example.com` gets no mail, so a password reset by email is not possible for these accounts.
- `setup_accounts.py` keeps both accounts disabled (`DISABLE`). It also lists the old faculty
  address, for a site that still has it.

The renamed accounts came to ic2 with the clone. To do the same on another site: back up, rename
each User (do not tick Merge), set First Name to the Full Name above and clear Last Name, untick
Enabled.

## Other notes

- The stray "Tools" entry on the Framework dock is gone (checked on ic2, the production clone,
  2026-12-11). No Tools module, dock row or sidebar is left. Only an inert v16 archive row
  (`Workspace Sidebar` "Tools") remains; Frappe keeps those rows for its sidebar conversion and
  nothing shows them, so it was left in place.
- CRM and Support are hidden on the ERPNext dock. This is for information only.
