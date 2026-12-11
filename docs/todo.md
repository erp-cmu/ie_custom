# To do

Open issues and unfinished tasks. What is already done, and why, is in
[2026-12_work_summary.md](2026-12_work_summary.md). Remove an item here when it is done, and
record it in a work summary.

## Website (IE People)

1. **Website worker account** (production). No user has the IE Website Reader role yet, so the
   department website cannot read `ie_custom.api.website.get_people`.
   - Create a **Website User** with only the IE Website Reader role.
   - Generate its API key and secret, and give them to the website worker as
     `Authorization: token <key>:<secret>`.
   - Test: `GET /api/method/ie_custom.api.website.get_people` with the token returns data; without
     the token it returns 403.

## Permissions

2. **Faculty permissions**: EDU Course CI, capstone evaluation (a Capstone Evaluator role in
   ie_capstone_project), own travel projects (needs a Project-to-Employee link). Faculty have only
   the Employee role until this is decided.
3. **Capstone roles**: CAP doctypes are System Manager only. Add Capstone Manager / Evaluator roles
   before the next evaluation round.
4. **More curriculum admins**: add them to `ASSIGN` in `setup_accounts.py`, or assign the
   IE Curriculum Admin profile in the User form.
5. **Accounts User** (in IE Travel Admin, needed for journal entries) also allows other accounting
   documents. If that is too broad, replace it with a custom role that has only Journal Entry and
   GL Entry.
6. **Test accounts** for each Role Profile, on development sites only (ic2). Use `@example.com`
   addresses: `cmu.com` is not a CMU domain, and mail to it goes to a third party.
