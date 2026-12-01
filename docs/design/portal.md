# Design doc: the portal (web pages for applicants, recruiters and hiring managers)

**Status:** built 2026-11-17; UI-1 to UI-12 pass (`tests/test_portal.py`); rule tests in `tests/test_portal_rules.py`; code in `src/jobsboard/web/`. Designed 2026-11-16. Gap-checked 2026-11-16: `portal-gap-check-reply.md`, `portal-gap-adjudication.md` (answers in §4.7). Not a backlog story: the backlog's stories are built through the JSON API, and at the start of Phase 1 the team chose "JSON API now, pages later". This doc designs the pages. Decided by Aditya Pothuri 2026-11-16: D1 to D5 (§8).

## 1. Problem
Every story is built, but only as a JSON API. An employee cannot sign in and apply, a recruiter cannot review a ranked list, and a hiring manager cannot compare candidates without a developer tool (Swagger UI at `/docs`). The system cannot be shown or used as a portal.

## 2. Scope
Server-rendered HTML pages, served by the same FastAPI app, for all three roles: sign-in; the job board; a posting with its privacy notice and an apply form; an applicant's applications, with resume upload, withdrawal and erasure; notifications; a recruiter's posting page (create, pipeline with stage moves, ranked list, hiring manager, close) and application page (score, explanation, documents, workflow with approve and refuse); and a hiring manager's "Hiring for" list and comparison. Plain HTML forms; no JavaScript; one stylesheet.

## 3. Non-goals
- No new business rule. Every page enforces exactly what the matching API endpoint enforces, by calling the same code (§4.1). Where a rule is an open question (Q-3, Q-5, Q-7, Q-8, Q-9, Q-12, Q-13, Q-14, Q-16), the page shows what the API does today.
- No change to any API endpoint, response or error body. `/docs` stays.
- No JavaScript, no HTMX, no CSS framework, nothing loaded from another site (D1, D3).
- No account management, password reset or SSO (Q-8). No public pages: every page but sign-in needs a session.
- No pagination, search or sorting beyond what the API already returns.
- No internationalisation: English only.

## 4. Interface

### 4.1 Where it lives and how it reuses the API
- Package `src/jobsboard/web/`: `routes.py` (an `APIRouter` included in `jobsboard.api.app`), `templates/` (Jinja2, autoescape on for `.html`), `static/portal.css` (served at `/static/portal.css` with Starlette's `StaticFiles`). Uses `jinja2` and `python-multipart`, already in `requirements.txt`. No new dependency.
- Each page handler calls, in process, the same function the matching API endpoint calls: either the endpoint function itself (they are plain Python functions taking the signed-in user, store, clock, storage and mailer) or the domain function it calls. Never over HTTP. Rules therefore stay in one place.
- The API's exception handlers (`@app.exception_handler`) return JSON. Page handlers catch the domain exceptions themselves and render HTML (§4.4), so a page never shows a JSON error.
- The portal's paths do not overlap the API's: the API keeps `/auth`, `/postings`, `/applications`, `/documents`, `/me`, `/erasure-requests`, `/workflow-runs`, `/docs`, `/openapi.json`. The portal adds `/`, `/login`, `/logout`, `/jobs…`, `/my…`, `/notifications`, `/recruiter…`, `/manager…`, `/static…`.

### 4.2 Sign-in and the session
- The portal uses the API's session: the same cookie (`jobsboard_session`, HttpOnly, SameSite=Lax, 8 hours, `Secure` when `SESSION_COOKIE_SECURE` is on), created by `create_session` and read by `user_for_token`. Signing in on the portal also signs in the API, and the reverse.
- `GET /login`: a form with email and password. `POST /login` (form fields `email`, `password`, `csrf_token`): on success sets the cookie and redirects (303) to `next` if it is safe (§4.3), else to the role's home (§4.4, Home). On failure: status 401, the form again with "Email or password is wrong." (the same text whatever was wrong, as the API), the email kept, the password not.
- `POST /logout` (form, `csrf_token`): ends the session (`end_session`), clears the cookie, redirects to `/login`. A button in every page's header. `GET /logout` is not served (405).

### 4.3 Requests, redirects and messages
- **Signed out.** Any page but `/login` and `/static/…`: 303 to `/login?next=<path and query>`. `next` is used only when it starts with a single `/` (not `//`, not `/\`), else ignored (no open redirect).
- **Wrong role.** Status 403 and the "Not allowed" page ("You don't have access to this page.", a link home). Nothing is changed.
- **Not found.** Status 404 and the "Not found" page. As in the API, an application being erased (S-9 D6), or another applicant's application, is "not found", with the same page.
- **Form posts.** Every `POST` is a form post (`application/x-www-form-urlencoded`, or `multipart/form-data` for uploads). On success: 303 to the page to show next, with `?done=<code>`; the page shows a fixed sentence for that code (table in §4.6) in a status box. Unknown codes are ignored. No user-supplied text is ever reflected from the query string.
- **Form errors.** On a domain error the handler renders the same page again (not a redirect) with the HTTP status the API uses for that error (401, 403, 404, 409, 413, 422, 507) and a fixed sentence for its error code (§4.6), above the form, with what the user typed kept (except passwords and files).
- **CSRF (D6).** Every form carries a hidden `csrf_token`. With a session: the token is `HMAC-SHA256(key = the session token, msg = "csrf")` in hex, so it needs no stored state and changes with each session; a form post whose token does not match gets 403 and the "Not allowed" page, and nothing changes. Before sign-in (the login form): a random token in a second cookie `jobsboard_csrf` (HttpOnly, SameSite=Strict, 1 hour, path `/login`), matched against the form field (double submit). Comparisons use `hmac.compare_digest`.
- **Headers on every portal response** (pages and redirects, not the API's JSON): `Content-Security-Policy: default-src 'self'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'`, `X-Content-Type-Options: nosniff`, `Referrer-Policy: same-origin`, `Cache-Control: no-store` (pages show personal data).
- **Escaping.** All values are rendered through Jinja autoescape; no `|safe` on any value that came from a user or a document.
- **Logging.** Page handlers log nothing a page's own API endpoint does not log; no names, emails, file contents or form values.

### 4.4 Pages by role
Every page has a header with the product name, the signed-in person's display name and role, links for their role (below), and a "Sign out" button; and a `<main>` with one `<h1>`.

**Home.** `GET /` redirects (303): applicant → `/jobs`; recruiter → `/recruiter`; hiring manager → `/manager`; support admin → `/admin/workflows` (S-19, added 2026-12-01); signed out → `/login`.

**Everyone signed in**
- `GET /jobs` — the job board: `list_open` (S-6), title, level, location, office name. Each title links to `/jobs/{posting_id}`.
- `GET /jobs/{posting_id}` — the posting (`get_posting`, without the hiring manager for non-recruiters, S-11 §4): description, level, location, office, required and preferred skills, status. For an **applicant** on an open posting they have not applied to: the privacy notice for this posting (`current_notice`, S-17: controller, jurisdiction, the notice's text) and an apply form (a required checkbox "I have read this privacy notice", a hidden `notice_version`). If they have applied: "You applied on {date}" with a link to that application. Recruiters see a link to `/recruiter/postings/{id}`; the assigned hiring manager sees a link to the comparison.
- `POST /jobs/{posting_id}/apply` (applicant): calls `apply` (S-7) with `notice_acknowledged` = the checkbox and the hidden `notice_version`. Success: 303 to `/my/applications/{application_id}?done=applied`. Errors: 422 `notice_not_acknowledged` (box not ticked, or the notice changed: the page shows the current notice again), 409 `already_applied`, 409 `posting_not_open`, 404.
- `GET /notifications` — the user's notifications (`notifications_for`, AG-8), newest first, each with its time and text. Applicants and hiring managers have the link; recruiters too.

**Applicant** (links: Jobs, My applications, Notifications)
- `GET /my/applications` — `applications_of` (S-2): posting title (linked), applied date, the S-2 status label, and when rejected S-13's "You reached: …" and feedback contact (name and email). Applications being erased are not listed (S-9 D6).
- `GET /my/applications/{application_id}` — one of their own applications: title, status label, the S-13 fields, the documents list (S-8: filename, size, uploaded time, status as "Processing", "Ready", "Refused: {refused_message}" or "Failed", and which one is current); then three forms:
  - **Upload a resume** (`file`, accept `.pdf,.docx,.png,.jpg,.jpeg`), shown unless the application is closed (Rejected or Withdrawn).
  - **Withdraw** — shown only in an open stage (Applied, Screened, Interview, Offer); a required checkbox "I understand this cannot be undone".
  - **Delete my application data** (erasure, S-9) — a required checkbox "I understand my application and documents will be erased".
- `POST /my/applications/{id}/documents` (multipart): calls the upload code (S-8). Success: 303 back with `done=uploaded`. Errors with their S-8 codes: 422 `no_file` (no file chosen; the API's 422 validation error), 409 `application_closed`, 409 `too_many_documents`, 413 `too_large`, 409 `erasure_pending`, 507 `storage_full`, 404. The file's type and content are checked later by the workflow (AG-1, AG-2), not at upload: a refused file shows on the documents list as "Refused: {refused_message}".
- `POST /my/applications/{id}/withdraw`: calls the withdraw endpoint (S-10). Without the checkbox: 422 with "Tick the box to confirm." and nothing changes. Success: 303 back with `done=withdrawn`. Errors: 409 `invalid_transition`, 404.
- `POST /my/applications/{id}/erase`: calls `request_erasure` (S-9). Without the checkbox: 422 as above. Success: 303 to `/my/applications?done=erasure_requested` (the application is no longer listed). Errors: 409 `erasure_pending`, 404.

**Recruiter** (links: Postings, New posting, Jobs, Notifications)
- `GET /recruiter` — every posting, open ones first, then closed (newest `created_at` first within each), any recruiter's (S-1: any recruiter may act on any posting), each with its status, the number of applications in each of the six stages (applications being erased not counted) and a link to `/recruiter/postings/{id}`. A new read function `all_postings(s: Session) -> list[dict]` in `db/postings.py`.
- `GET /recruiter/postings/new` and `POST /recruiter/postings/new` — the create form (S-6): title, description, level (select), location, office (select of seeded offices), required skills and preferred skills (each one text field, comma-separated; order kept; §4.7), hiring manager email (optional, S-11). Success: 303 to `/recruiter/postings/{id}?done=posting_created`. Error: 422 `invalid_posting` with its `field` and S-6's `reason` shown next to that field (an unusable hiring manager email is also `invalid_posting`, field `hiring_manager_email`, S-11).
- `GET /recruiter/postings/{posting_id}` — the posting, then:
  - **Ranked list** (S-3, S-4, S-12): rank, the applicant's display name (D4), fit score, "Does not meet minimum" flag, missing required skills; unscored ones after, marked "Not scored yet". Each name links to the application page.
  - **Pipeline** (S-1, S-10): one section per stage in `Stage` order, each listing display names (linked) with a small form per application: a select of the stages `allowed_next` allows from its current stage, and a "Move" button. No form for Rejected or Withdrawn (final).
  - **Hiring manager** (S-11): the current one (name and email) and a form to set, change or clear it by email.
  - **Close posting** (S-6), shown while open, with a required confirm checkbox.
- `POST /recruiter/applications/{id}/stage` (field `to_stage`, and `back` = `posting` or `application` to choose where to return): calls the stage endpoint (S-1). Success: 303 back with `done=moved`. Error: 409 `invalid_transition` (both stages named), 422 for an unknown stage, 404.
- `POST /recruiter/postings/{id}/hiring-manager` (field `hiring_manager_email`, empty clears), `POST /recruiter/postings/{id}/close` (confirm checkbox): call the S-11 and S-6 code. Success: 303 back with `done=manager_set` / `done=closed`.
- `GET /recruiter/applications/{application_id}` — the applicant's display name (D4), posting (linked), stage, jurisdiction; fit score, meets minimum, matched and missing skills, and S-12's explanation (`application_detail`); the stage form; the documents list as the applicant sees it, plus a "Download" link per clean document to the API's `/documents/{id}/download`; and the workflow (S-18, `runs_for_subjects`): each run's workflow, status, current step and reason, and each step attempt's name, attempt, status, error and reviewer. A run with status `paused` shows "Held for review: {reason}" and two forms, **Approve** and **Refuse**.
- `POST /recruiter/workflow-runs/{run_id}/approve` and `/refuse`: call the review endpoints (architecture §4.4), and 303 back to the application page with `done=approved` / `done=refused`. The application page is found from the run (its subject is a document of the application, or the application itself). Errors: 409 `run_not_paused` (shows the run's status), 404.

**Hiring manager** (links: Hiring for, Jobs, Notifications)
- `GET /manager` — "Hiring for" (D5): postings whose `hiring_manager_id` is this manager, open first, then by `created_at` newest first within each group; title, status, office; each links to its comparison. A new read function `postings_managed_by(s: Session, user_id: str) -> list[dict]` in `db/postings.py`, returning `get_posting`'s view for each.
- `GET /manager/postings/{posting_id}/compare` — the comparison (S-11 `comparison`, for the assigned manager or any recruiter, as the API): per candidate, display name, stage, fit score, matched and missing required skills, explanation; and "{n} candidate(s) not shown" when `hidden_count` > 0, without saying why (S-5). Recruiters reach it from the posting page.

**Support admin** (link: Workflows; added 2026-12-01, S-19)
- `GET /admin/workflows` — "Workflow monitor" (`docs/design/S-19.md`): agent health (E9) at the top, with one card per service and per agent step; then counts of runs by status and queued jobs, the per-agent table and the 50 most recent runs (E8), each with a colour-coded strip of its steps. Filters (workflow, run status, last hour / 24 hours / 7 days / all) are a GET form; a value the API would refuse is dropped. Read only: no forms post from this page. Every colour has its status written next to it (D3).

### 4.5 Look and accessibility (D3)
- One stylesheet, `static/portal.css`, written for this repo; system fonts; readable at 320 px wide (no horizontal scroll) and on a desktop; light colours with enough contrast (WCAG AA for text); visible keyboard focus.
- Semantic HTML: one `<h1>` per page, `<table>` with `<th scope>` for lists of records, every input with a `<label>`, buttons as `<button>`, status messages in `role="status"` and errors in `role="alert"`.
- Dates shown as `YYYY-MM-DD HH:MM UTC`.
- Every page works with JavaScript off (there is none).

### 4.6 Messages
Success (`done=`): `applied` "Application sent."; `uploaded` "Resume uploaded. It is being checked."; `withdrawn` "Application withdrawn."; `erasure_requested` "Your application is being erased."; `posting_created` "Posting created."; `moved` "Stage changed."; `manager_set` "Hiring manager updated."; `closed` "Posting closed."; `approved` "Approved. Processing continues."; `refused` "Refused. Processing stopped."; `signed_out` "You have signed out."; `signed_in_again` "Your session ended. Please sign in again."

Errors (by API error code): `invalid_credentials` "Email or password is wrong."; `notice_not_acknowledged` "Please read the privacy notice and tick the box to apply."; `already_applied` "You have already applied for this job."; `posting_not_open` "This job is no longer open."; `application_closed` "This application is closed, so no more files can be added."; `too_many_documents` "You have uploaded the most files allowed for one application."; `too_large` "That file is too large."; `no_file` "Choose a file to upload."; `storage_full` "Uploads are paused. Please try again later."; `invalid_transition` "This application can't move from {from} to {to}."; `erasure_pending` "Erasure has already been requested."; `run_not_paused` "This item is no longer waiting for review (it is {status})."; `invalid_posting` "Please check the form: {reason}" (S-6's `reason`); `confirm_required` "Tick the box to confirm."; `posting_not_found`, `application_not_found`, `run_not_found`: the "Not found" page; `forbidden`: the "Not allowed" page. Any other error: "Something went wrong. Please try again." with the API's status.

### 4.7 Details (settled by the gap check)
Numbers in brackets are the gap check's questions.
- **Calling the API code [6–8].** Page handlers declare the same dependencies (`CurrentUser` replaced by the portal's own user check, the store via `get_store`, the clock via `get_clock`, storage via `get_storage`, the mailer via `get_mailer`, `BackgroundTasks`) and pass them to the endpoint function. Endpoints raise domain exceptions (`ApplicationNotFound`, `InvalidTransition`, `InvalidPosting`, …), never `HTTPException`; the portal maps each exception class to its API error code and status (the same as the API's exception handlers). The portal validates form fields itself before calling: a missing file is `no_file` (422); an unknown `to_stage` is `invalid_stage` (422, "Choose a stage from the list."); a missing or empty required text field is `invalid_posting` from S-6's own checks (the portal passes empty strings through). Upload's `storage_full` comes back as a `JSONResponse` with status 507; the portal treats that status as `storage_full`.
- **Page versus API [9].** The API is the truth. Forms offer only what `allowed_next` allows from the current stage (so a recruiter's select includes Withdrawn, as S-10 allows; Offer offers only Withdrawn); the withdraw form shows exactly when `allowed_next` of the current stage contains Withdrawn.
- **`next` [10, 21].** `GET /login` validates `next` (§4.3) and, if safe, puts it in a hidden field `next`; the POST validates it again. Only a safe path is ever rendered, escaped, so R5 holds. For a signed-out POST, `next` is the page the form came from: the path with the last segment removed for `/my/applications/{id}/…` (the application page), `/recruiter/postings/{id}` for posting forms, `/recruiter/applications/{id}` for stage moves with `back=application`, `/recruiter` otherwise, `/jobs/{id}` for apply, `/recruiter` for review. The redirect carries `done=signed_in_again` on the login page.
- **Signed-in user at `/login` [11].** Redirect (303) to their home.
- **Login CSRF cookie [12, 13].** Set on every `GET /login` that renders the form, and the same value reused if the cookie is already present and well-formed (64 hex characters), so two tabs share it. Missing, expired or mismatched: status 403 and the login form again (not the "Not allowed" page) with "Your sign-in form expired. Please try again." (`csrf_login`).
- **Logout [14, 15].** Redirects to `/login?done=signed_out`. With no or an expired session it just clears the cookie and redirects the same way. A bad CSRF token gets 403 "Not allowed" and the session stays.
- **Empty login fields [16].** 401 with "Email or password is wrong.", as for a wrong password; the authenticate call is skipped.
- **Stale cookie [17].** On the redirect to `/login`, a cookie that names no live session is deleted.
- **Login attempts [18].** No limit when this was designed; since 2026-11-17, 3 failures in a row lock an address for 15 minutes on both paths (`login-limit.md`, A-22): the portal answers 429 "Too many attempts. Try again in N minutes."
- **CSRF key [19].** The raw cookie value the browser sends (the token itself; the database stores only its hash, and is not used).
- **Check order [20].** Session (redirect), then CSRF on posts (403), then role (403), then the thing exists and is theirs (404), then the action's own checks in the API's order. So an applicant opening `/recruiter/applications/999` gets 403.
- **Unmatched paths and 405 [22].** Paths starting with a portal prefix (`/login`, `/logout`, `/jobs`, `/my`, `/notifications`, `/recruiter`, `/manager`, and `/` itself) that match no portal route get the HTML "Not found" page (404); a wrong method on a portal route gets an HTML page "Not allowed" with status 405. Any other path keeps Starlette's JSON responses (the API).
- **Headers [23].** The §4.3 headers go on every response for a portal path, including redirects, 403/404/405 pages; `/static/portal.css` gets them too, except `Cache-Control: public, max-age=3600`.
- **401 [24].** Only `POST /login` returns 401. Every other auth failure redirects.
- **Unexpected errors [25].** Not caught by the portal: they become the server's normal 500 and are logged by the server as today. "Any other error" in §4.6 means an API error code the table does not list.
- **`done` on another page [26].** Each page shows only the codes in its own list: `/my/applications/{id}`: `applied`, `uploaded`, `withdrawn`; `/my/applications`: `erasure_requested`; `/recruiter/postings/{id}`: `posting_created`, `moved`, `manager_set`, `closed`; `/recruiter/applications/{id}`: `moved`, `approved`, `refused`; `/login`: `signed_out`, `signed_in_again`. Others are ignored.
- **Which form failed [27].** The message is shown once, at the top of `<main>`, naming the form's heading ("Move stage: …", "Hiring manager: …", "Close posting: …"); what the user typed is kept in that form.
- **Upload size [28].** `MAX_UPLOAD_MB` MiB, 10 by default (A-12), at most 5 files per application (S-8 D2), both shown next to the upload form. The CSRF field must come before the file field in the form; the size check is S-8's own (while storing), not a middleware limit, so a too-large file gets the HTML 413.
- **Closed postings [29].** `/jobs/{id}` shows a closed posting to anyone signed in, with "This job is closed." instead of the apply form.
- **Comparison link [30].** The page reads the posting row's `hiring_manager_id` directly and shows the link when it is the viewer's id; the manager's name is still shown to recruiters only.
- **Privacy notice [31–34].** `current_notice` always returns one (S-17: a notice for every jurisdiction). The text is plain text; blank lines separate paragraphs, shown as `<p>` elements, escaped. The jurisdiction comes from both offices (S-17 `resolve`). When the box was ticked but the version is stale: "The privacy notice has changed. Please read it again and tick the box." (`notice_changed`, 422); not ticked: the §4.6 sentence.
- **Already applied [35].** Any application of theirs to the posting not being erased, whatever its stage. S-7 blocks applying again whatever the stage, so a withdrawn applicant cannot reapply (S-10 R4). An application being erased: the posting page shows neither the apply form nor a link; applying gets 409 `already_applied` (S-7 counts it).
- **Dates [36, 76].** Every time, including "applied on", as `YYYY-MM-DD HH:MM UTC`. Stored times are timezone-aware (`DateTime(timezone=True)`), converted to UTC.
- **Notifications [37].** No read state and no limit: all, newest first, as `notifications_for` returns.
- **Header [38, 39].** Product name "Example Group Jobs". Role labels: "Applicant", "Recruiter", "Hiring manager", and since S-19 "Support admin". `display_name` is required on every account (the seed and `jobsboard.users` set it); if it were empty the email is shown.
- **Checkbox fields [40].** Apply: `notice_acknowledged=yes`; withdraw, erase and close: `confirm=yes`. Any other value or none is "not ticked".
- **Document statuses [41–43, 63].** S-8's `derive_status` gives exactly four: `processing` → "Processing", `clean` → "Ready", `refused` → "Refused: {refused_message}", `failed` → "Failed". "Current" is S-8's: the newest Ready document, marked "(current)". Sizes in KB (1 decimal) under 1 MiB, else MB (1 decimal). Download links only for Ready documents.
- **Upload form [44, 45, 46].** Hidden (with "You have uploaded 5 of 5 files.") once there are 5 documents; hidden on a closed application. `accept` is a hint only; S-8 and AG-1/AG-2 decide (they accept PDF, DOCX, JPEG and PNG). A chosen file with 0 bytes is uploaded (AG-1 refuses it later as `empty`); no file chosen is `no_file`.
- **Erasure form [47].** Shown at every stage (S-9 D5).
- **Offer [48].** Yes: `allowed_next(Offer)` is {Withdrawn} (S-10).
- **Stage names in messages [49, 67].** Recruiter pages use the stage values (Applied, Screened, Interview, Offer, Rejected, Withdrawn); applicant pages use S-2 labels. Run statuses are shown as their values with a capital letter ("Running", "Done").
- **Recruiter home counts [51].** A row per posting, one column per stage in `Stage` order, zeros shown.
- **Create form [52–54].** Level is a free text field (S-6: up to 50 characters), not a select. The office select lists every office row (`OfficeRow`, ordered by name), read in the handler. Skills are split on commas and blank pieces (for example from a trailing comma) are dropped by the portal, since S-6 refuses an empty item; S-6 then trims and removes repeats (same after `strip()` and `casefold()`, first spelling kept), as it does today. A skill cannot contain a comma in this form. S-6 reports one field at a time.
- **Ranked list [55, 56].** Exactly S-3's: open stages only, not being erased; ties as S-3 orders them; fit scores as whole numbers 0–100. Every unscored application shows "Not scored yet" whatever the reason; the application page shows its documents' statuses.
- **Pipeline [57].** All six stage sections are shown, empty ones with "None".
- **`back` [59, 69].** `back=application` returns to `/recruiter/applications/{id}`; anything else to `/recruiter/postings/{posting_id}`. On an error that page is rendered with the message. The application page's stage form is the same, with `back=application`.
- **Hiring manager and close [60, 61].** Unknown or non-manager email: 422 `invalid_posting`, field `hiring_manager_email`, reason "not a hiring manager", shown as "Hiring manager: not a hiring manager". An empty field clears the manager (S-11 allows clearing). Closing a closed posting is not an error (S-6 R7 keeps the first close); the close form is not shown on a closed posting. Stage moves and the hiring manager form stay on a closed posting.
- **Jurisdiction [62].** The application's own `jurisdiction` field (fixed when applying, S-17).
- **Workflow [64, 65].** Runs for the application and its documents, oldest first (S-8 D5, `runs_for_subjects`). Run statuses: running, paused, done, failed, rejected, cancelled; step statuses: ok, retry, reject, needs_review, approved, refused; shown capitalised with underscores as spaces. The reviewer is shown by display name (looked up from the stored account id).
- **Approve and refuse [66, 68].** No reason and no checkbox (the API takes none). A run whose application is being erased is 404 (architecture §4.4).
- **Hiring for [70, 71].** See §4.4.
- **Hidden count [72].** "1 candidate not shown." or "{n} candidates not shown."
- **Comparison access [73, 74].** As the API: a hiring manager not assigned to the posting gets 404 (S-11); an applicant gets 403. Candidates are exactly S-11's (Interview and Offer).
- **Narrow screens [75].** Each wide table sits in a container with `overflow-x: auto`, so the page itself never scrolls sideways.
- **UI-12 text [78].** AG-8's `stage_changed` text: "Your application for {title} is now: Under review." after a move to Screened.

## 5. Data
No migration. Two new read functions, `postings_managed_by` and `all_postings` (§4.4). Display names come from `users.display_name`, read with the application's `applicant_id`.

## 6. Rules
- **R1 (same rules as the API).** For every page action, the outcome (allowed or not, what changes, which error) is the one the matching API endpoint gives for the same user and data.
- **R2 (signed out).** Every page but sign-in redirects to sign-in, keeping a safe `next`.
- **R3 (roles).** Applicant pages: applicants only, own applications only. Recruiter pages: recruiters only. The comparison: the assigned manager or any recruiter. The workflow monitor: support admins only (S-19). Otherwise 403 (role) or 404 (not theirs, missing, or being erased).
- **R4 (CSRF).** No form post without a valid `csrf_token` changes anything.
- **R5 (no reflection).** Nothing from the query string is rendered except via the fixed `done` table; every other value is escaped.
- **R6 (names, D4).** Recruiter pages show the applicant's display name, never their email or office. The comparison shows only what S-11 shows.
- **R7 (manager privacy).** A hiring manager never sees a candidate who reports to them (S-5, through S-11's `comparison`), and is told only a count.
- **R8 (no new data).** The portal stores nothing new: no tables, no extra cookies beyond the session and the login CSRF cookie.

## 7. Edge cases
- The session expires while a form is open: the post redirects to sign-in with `next` = the page (not the post); the form must be submitted again.
- An applicant has two tabs open and withdraws in one: the other tab's withdraw gets 409 with the message.
- The privacy notice changes between opening the posting and applying: 422 and the new notice is shown.
- An application is erased while a recruiter has its page open: their next action gets the "Not found" page.
- A run is approved by another recruiter first: 409 `run_not_paused`.
- A posting title or document filename containing HTML is shown as text.
- A recruiter who is also listed as a posting's hiring manager cannot happen (S-11 requires the hiring manager role).

## 8. Decisions (D) and open questions (OQ)
- D1 (Aditya Pothuri 2026-11-16). Server-rendered HTML with Jinja2 and plain forms; no HTMX or JavaScript. `architecture.md` §4.4's "Jinja2 + HTMX" becomes "Jinja2".
- D2 (Aditya Pothuri 2026-11-16). All three roles in the first version.
- D3 (Aditya Pothuri 2026-11-16). One small stylesheet written for this repo; nothing loaded from another site.
- D4 (Aditya Pothuri 2026-11-16). Recruiter pages identify applicants by display name only (no email or office), as S-11 D4 does for managers.
- D5 (Aditya Pothuri 2026-11-16). A hiring manager's home lists the postings assigned to them, open and closed, open first, each linking to its comparison.
- D6 (design). CSRF tokens derived from the session token (§4.3), and a double-submit cookie for the login form; with SameSite=Lax cookies this covers both cross-site posts and login CSRF.
- D7 (design). Messages after a redirect come from a fixed table keyed by `done`, not from user text or a cookie.
- D8 (design, gap check). A recruiter's home lists every posting, closed ones included, so a closed posting's pipeline stays reachable.
- No open question is answered here. Where the pages touch one (for example Q-14, telling the recruiter about refused files), they show what the API does today.

## 9. Acceptance checks and tests
Tests in `tests/test_portal.py` (one module-level skip), through `TestClient`, reading pages with the standard library's `html.parser` (no new dependency) and submitting the forms they find, with the form's own `csrf_token`. Written in the design step and skipped (`reason="portal not built yet"`) until the build; the skips are removed with Aditya's approval. No existing test changes.

- **UI-1 (sign-in).** Given a seeded applicant, When they open `/` signed out, Then they are redirected to `/login`; When they submit the login form with the right password, Then they reach `/jobs` and the header shows their display name. With a wrong password the response is 401 with "Email or password is wrong." and no session cookie.
- **UI-2 (apply).** Given an open posting, When an applicant opens it, Then the page shows the privacy notice's controller and an apply form; When they submit it without ticking the box, Then 422 and no application exists; When they tick it and submit, Then they reach their application's page with "Application sent." and `/my/applications` lists the posting as "Received".
- **UI-3 (upload).** Given an applicant's open application, When they upload a DOCX resume through the form, Then their application page lists the file as "Processing".
- **UI-4 (review).** Given a UK applicant's resume held at compliance, When the recruiter opens the application page, Then it shows "Held for review" with Approve and Refuse; When they approve and the run then finishes, Then the page shows the fit score and the explanation.
- **UI-5 (stage move).** Given an application at Applied, When the recruiter moves it to Screened from the posting page, Then the pipeline lists it under Screened and the applicant's list shows "Under review"; When a move is not allowed (for example from Rejected), Then 409 and the message names both stages.
- **UI-6 (comparison).** Given a posting with candidates at Interview, one of whom reports to the assigned manager, When that manager opens "Hiring for" and then the comparison, Then the other candidates are shown by name and "1 candidate not shown" appears, without that candidate's name.
- **UI-7 (withdraw and erase).** When an applicant withdraws through the form with the box ticked, Then the status shows "Withdrawn" and the upload and withdraw forms are gone; When they request erasure, Then the application is no longer in their list.
- **UI-8 (access).** Signed out, `/recruiter` redirects to `/login?next=/recruiter`; a `next` of `//evil.example` is ignored after sign-in. An applicant opening `/recruiter` gets 403; another applicant's application page gets 404.
- **UI-9 (CSRF).** A form post with a missing or wrong `csrf_token` gets 403 and changes nothing (checked for apply and stage move).
- **UI-10 (escaping and headers).** A posting titled `<script>alert(1)</script>` appears as text on the board, not as a tag; every page carries the §4.3 headers.
- **UI-11 (create posting).** When a recruiter submits the new-posting form with comma-separated skills, Then the posting page shows them in order; with no title, 422 and S-6's reason.
- **UI-12 (notifications).** After a stage move, the applicant's `/notifications` page shows the S-2 notice text.

In tests, workflow runs are finished with `run_inline` and the fake adapters (`fake_context`), as in the existing tests; no worker runs.

Build files: `src/jobsboard/web/` (routes, templates, static), `src/jobsboard/api.py` (include the router and mount static), `src/jobsboard/db/postings.py` (`postings_managed_by`, `all_postings`), `scripts/demo.sh` (after the walkthrough, print `Portal: http://localhost:8000/` first in the "Look around yourself" list), README, `docs/design/architecture.md` §4.4 (team docs; this is a personal clone, Aditya approves design changes).
