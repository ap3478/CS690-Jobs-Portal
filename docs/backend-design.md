# Backend design: S-1 status pipeline and S-3 ranked applicants

**Status:** written 2026-11-28 for the final milestone, from §4 to §6 of `docs/design/S-1.md` and
`docs/design/S-3.md`, the table models in `src/jobsboard/db/` and the Alembic migrations
`0001` to `0019`. Drafted by Claude Code; the team reviews it and owns every decision (see the
ledger). The backend already exists, so this file records the design the code was built to and
names where each rule is enforced. A change to anything here follows the order in `AGENTS.md`:
this file first, then the test, then the code.

Scope: the two design-doc stories of this milestone.

| Story | Acceptance criteria | Design doc |
| --- | --- | --- |
| S-1 status pipeline | AC-1, AC-2, AC-3, AC-4 | `docs/design/S-1.md` |
| S-3 ranked applicants with a minimum flag | AC-6, AC-7, AC-8 | `docs/design/S-3.md` |

Both stories need sign-in (recruiter-only views, S-1 D5 and S-3 D4), a posting (S-6), an
application (S-7) and, for S-3, the stored fit score (S-4, written by the Gauge agent, AG-6). Only
the parts of those tables and endpoints that the two stories use are described here; the other
stories' columns and endpoints are in their own design docs.

## 1. Data model

PostgreSQL 18 (Docker volume `pgdata`, so data survives a restart). The schema comes only from
the Alembic migrations in `src/jobsboard/db/migrations/versions/`; the SQLAlchemy models mirror
them. Ids are server-set `uuid4().hex` strings of 32 characters unless stated.

### 1.1 `offices`
| Field | Type | Required | Unique | Notes |
| --- | --- | --- | --- | --- |
| `id` | varchar(32) | yes | primary key | e.g. `us-nyc` |
| `name` | text | yes | | |
| `country` | char(2) | no | | ISO 3166-1 alpha-2, upper case (check `ck_offices_country`) |
| `legal_entity` | text | yes | | |
| `transfer_basis` | text | no | | waits on Q-11 |

### 1.2 `users`
| Field | Type | Required | Unique | Notes |
| --- | --- | --- | --- | --- |
| `id` | varchar(32) | yes | primary key | |
| `email` | text | yes | **unique** | stored lower case (check `ck_users_email_lower`) |
| `password_hash` | text | yes | | Argon2id; never returned |
| `display_name` | text | yes | | |
| `role` | varchar(16) | yes | | `recruiter`, `applicant`, `hiring_manager` or `support_admin` (check `ck_users_role`; `support_admin` added 2026-12-01, migration `0020_support_admin.py`) |
| `manager_id` | varchar(32) → `users.id` | no | | never the user's own id (check `ck_users_not_own_manager`) |
| `office_id` | varchar(32) → `offices.id` | yes | | |
| `created_at` | timestamptz | yes | | server default `now()` |

### 1.3 `sessions` (sign-in)
| Field | Type | Required | Unique | Notes |
| --- | --- | --- | --- | --- |
| `token_hash` | varchar(64) | yes | primary key | SHA-256 of the cookie's token; the token itself is never stored |
| `user_id` | varchar(32) → `users.id` (cascade) | yes | | |
| `created_at`, `expires_at` | timestamptz | yes | | 8 hours |

### 1.4 `postings` and `posting_skills`
| Field | Type | Required | Unique | Notes |
| --- | --- | --- | --- | --- |
| `postings.id` | varchar(32) | yes | primary key | returned as `posting_id` |
| `title`, `description`, `level`, `location` | text | yes | | non-empty, no control characters, length limits (S-6 §5) |
| `office_id` | varchar(32) → `offices.id` | yes | | |
| `status` | varchar(8) | yes | | `open` or `closed` (check `ck_postings_status`) |
| `created_by` | varchar(32) → `users.id` | yes | | the recruiter |
| `created_at` | timestamptz | yes | | |
| `closed_at` | timestamptz | no | | set exactly when `status = 'closed'` (check `ck_postings_closed_at`) |
| `posting_skills.posting_id` | → `postings.id` (cascade) | yes | (`posting_id`, `normalized`) **unique** | part of primary key |
| `posting_skills.kind` | varchar(9) | yes | | `required` or `preferred` (check `ck_posting_skills_kind`) |
| `posting_skills.position` | integer | yes | | order as entered |
| `posting_skills.skill` | text | yes | | spelling as entered, trimmed |
| `posting_skills.normalized` | text | yes | | `strip().casefold()` (S-3 R1) |

### 1.5 `applications` (S-1, S-3)
| Field | Type | Required | Unique | Notes |
| --- | --- | --- | --- | --- |
| `application_id` | varchar(32) | yes | primary key | |
| `seq` | bigint identity | yes | **unique** | creation order for the pipeline view |
| `posting_id` | varchar(32) → `postings.id` | yes | (`posting_id`, `applicant_id`) **unique** | |
| `applicant_id` | varchar(32) → `users.id` | yes | | |
| `stage` | varchar(16) | yes | | one of the six stages (check `ck_applications_stage`) |
| `applied_at` | timestamptz | yes | | S-3 D5 tie-break |
| `created_at` | timestamptz | yes | | server default |
| `jurisdiction` | varchar(8) | yes | | fixed at apply time (S-17) |
| `erasure_requested_at` | timestamptz | no | | set by an erasure request; hides the application (S-9 D6) |
| `stage_before_rejection` | text | no | | S-13; never returned |
| other S-17/AG-4 columns | | no | | `compliance_profile_version`, `notice_version`, `notice_ack_at`, `lawful_basis`, `retention_until`, `llm_allowed` |

### 1.6 `scores` (S-3 input, written by AG-6 Gauge)
| Field | Type | Required | Unique | Notes |
| --- | --- | --- | --- | --- |
| `application_id` | varchar(32) → `applications` (cascade) | yes | primary key | at most one score per application |
| `fit_score` | integer | yes | | 0 to 100 (check `ck_scores_fit_score`) |
| `matched_required`, `missing_required`, `matched_preferred`, `missing_preferred` | jsonb list of text | yes | | |
| `meets_minimum` | boolean | yes | | |
| `w_req`, `w_pref` | numeric | yes | | weights used |
| `scorer_version` | text | yes | | |
| `scored_at` | timestamptz | yes | | |
| `explanation`, `explanation_source` | text | no | | S-12 |

No endpoint writes a score (S-4 D3); the worker's Gauge agent does, after a resume is read.

## 2. Rules the stored data always keeps (INV)

Each rule names where it is enforced. "DB" is a constraint in PostgreSQL, so it also holds for
any caller that bypasses the API. "Model" is the Pydantic request model, which rejects bad input
with 422 before any logic runs. "Code" is a check in the backend. No rule is enforced only in the
page: the portal calls the same functions as the API (portal.md R1).

| ID | Rule | From | Enforced in | Where |
| --- | --- | --- | --- | --- |
| INV-1 | An application's `stage` is always one of Applied, Screened, Interview, Offer, Rejected, Withdrawn, spelled exactly. | S-1 §5, D1; S-10 | DB + Model | check `ck_applications_stage` (migration `0018_withdrawn.py`, model `db/models.py:37`); `MoveStageBody.to_stage: Stage` (`api.py:145`) answers 422 for any other string |
| INV-2 | A new application is always at Applied. | S-1 §5 | Code | `SqlApplicationStore.create` (`db/stores.py:54`) |
| INV-3 | A stage changes only to a stage in `allowed_next` of its current stage: Applied → Screened, Rejected, Withdrawn; Screened → Interview, Rejected, Withdrawn; Interview → Offer, Rejected, Withdrawn; Offer → Withdrawn; Rejected and Withdrawn are final. Anything else is refused with 409. | S-1 R1, R2; S-10 | Code | `_ALLOWED` (`pipeline.py:45`) and `move_stage` (`pipeline.py:110`); the row is locked while it moves (`db/stores.py:76`), so two concurrent moves cannot both pass the check |
| INV-4 | A refused request (401, 403, 404, 409, 422) changes no stored data. | S-1 R4 | Code | one transaction per request, rolled back when the request raises: `get_store` (`api.py:132`) and `transaction()` (`db/engine.py:25`) |
| INV-5 | Each application of a posting is in exactly one stage at a time, so, unless it is being erased, it appears in exactly one stage list of the pipeline view; an application being erased appears in none (S-9 D6, E6). | S-1 R5; S-9 D6 | DB | `application_id` is the primary key and `stage` is one non-null column (`db/models.py`) |
| INV-6 | An employee has at most one application per posting. | S-7 R3, A-13 | DB + Code | unique `uq_applications_posting_applicant` (migration `0005_apply.py`); `apply` checks first and answers 409 `already_applied` (`applications.py:119`) |
| INV-7 | An application always points at an existing posting and an existing user. | S-7 D4 | DB | foreign keys `fk_applications_posting`, `fk_applications_applicant` (migration `0005_apply.py`) |
| INV-8 | A stored fit score is an integer from 0 to 100, and an application has at most one. | S-3 §5, S-4 | DB + Code | check `ck_scores_fit_score` and primary key on `scores.application_id` (migration `0006_scores.py`); `rank_applicants` rejects anything else (`ranking.py:57`) |
| INV-9 | No two accounts share an email (compared lower case). | auth | DB | `users.email` unique and `ck_users_email_lower` (migration `0003_accounts.py`) |
| INV-10 | A posting's skills are unique after `strip().casefold()`. | S-6 §5, S-3 D1 | DB | unique (`posting_id`, `normalized`) on `posting_skills` (migration `0004_postings.py`) |
| INV-11 | Only a signed-in recruiter can move a stage or read the pipeline or the ranked list. | S-1 D5, S-3 D4 | Code | `require_role(Role.RECRUITER)` (`auth/web.py:96`) on each endpoint (`api.py:179`, `api.py:203`, `api.py:211`): 401 signed out, 403 other roles |
| INV-16 | Only a signed-in support admin can read the workflow observability view (E8). It never returns a step's output or input hash, and reading it changes no stored data. | Support admin observability (2026-12-01) | Code | `require_role(Role.SUPPORT_ADMIN)` on `GET /admin/workflow-runs` (`api.py`): 401 signed out, 403 other roles; `orchestrator/observability.py` selects only the columns listed in §3.4 and only reads |
| INV-17 | Only a signed-in support admin can read agent health (E9). It reads no step output, input hash or file content, and changes no stored data; its one outside call is a ClamAV `PING`. | Agent health (2026-12-01) | Code | `require_role(Role.SUPPORT_ADMIN)` on `GET /admin/health` (`api.py`): 401 signed out, 403 other roles; `orchestrator/health.py` only reads |

Rules on what the ranked list returns. These are not stored, but every response must keep them,
and they are tested the same way:

| ID | Rule | From | Enforced in | Where |
| --- | --- | --- | --- | --- |
| INV-12 | `meets_minimum` is true exactly when `missing_required` is empty, and `flag` is `"Does not meet minimum"` exactly when `meets_minimum` is false (otherwise `null`). | S-3 R1, R2 | Code | `rank_applicants` (`ranking.py:82`, `ranking.py:83`) |
| INV-13 | No flagged entry is listed above an entry that meets the minimum; within each group `fit_score` never increases; ties go to the earliest `applied_at`, then `application_id`; unscored applications come last. | S-3 R3, R4, D5, D6 | Code | sort key `order` (`ranking.py:85`); unscored tail in `ranked` (`api.py:211`) |
| INV-14 | The ranked list contains every application of the posting that is not Rejected, not Withdrawn and not being erased, each exactly once. | S-3 R5, D6 | Code | the query in `ranked` (`api.py:220`, `api.py:221`); `DuplicateApplication` (`ranking.py:59`) |
| INV-15 | Reading the ranked list changes no stage and no stored data. | S-3 R6, AC-8 | Code | `ranked` only selects (`api.py:211`) |

Line numbers are at commit `fba168c`; FINAL.md's invariant table gives each rule's test.

## 3. API contract

The JSON API is served by FastAPI at `http://127.0.0.1:8000` (`src/jobsboard/api.py`, sign-in in
`src/jobsboard/auth/web.py`). Sign-in sets an HttpOnly session cookie; every other endpoint here
reads it. The generated description is committed as `docs/openapi.json` (`make openapi`).

### 3.1 The error shape

Every error response has one top-level key, `detail`:

```json
{"detail": {"error": "invalid_transition", "from_stage": "Applied", "to_stage": "Interview"}}
```

`detail.error` is a stable snake_case code; the other keys of `detail` are that error's values
(listed per row below). The one exception is a request FastAPI's validation rejects (wrong type,
missing field, bad JSON, unknown stage name): it answers 422 with `detail` as FastAPI's list of
problems, `{"detail": [{"type", "loc", "msg", "input"}]}`. Code that reads errors checks the
status code first, then `detail.error` when `detail` is an object.

### 3.2 Endpoints the two stories need

Errors are checked in this order on every row: 401, 403, 422 (request model), 404, then 409.
Here "422 (request model)" means only FastAPI's validation of the body or query; a 422 that a
domain check raises (such as E4's `notice_not_acknowledged`) comes where that row says. E4 gives
its own order.

| # | Method and path | Request body | Success | Errors | ACs |
| --- | --- | --- | --- | --- | --- |
| E1 | `POST /auth/login` | `{"email": str, "password": str}` | 200 `{"user_id", "email", "display_name", "role", "office_id"}` and the session cookie | 401 `invalid_credentials` (wrong email or password); 422 bad body; 429 `too_many_attempts` with `retry_after_seconds` and a `Retry-After` header (3 failures lock the address for 15 minutes) | all (sign-in) |
| E2 | `POST /postings` (recruiter) | `{"title", "description", "level", "location", "office_id": str, "required_skills": [str], "preferred_skills": [str], "hiring_manager_email": str}`; skill lists and `hiring_manager_email` optional (S-11) | 201 posting `{"posting_id", "title", "description", "level", "location", "office_id", "office_name", "required_skills", "preferred_skills", "status": "open", "created_at", "closed_at": null}` | 401 `not_signed_in`; 403 `forbidden`; 422 `invalid_posting` with `field` and `reason` (also `field: "hiring_manager_email"` when that email is not a hiring manager's, S-11), or a bad body; 404 `office_not_found` with `office_id` | AC-1 to AC-4, AC-6 to AC-8 (Given: posting P) |
| E3 | `GET /postings/{posting_id}/privacy-notice` (any signed-in user) | none | 200 `{"posting_id", "jurisdiction", "notice_version", "controller": {"legal_entity", "office_name", "contact_email"}, "text"}` | 401 `not_signed_in`; 404 `posting_not_found` with `posting_id` | AC-1 to AC-4 (Given: an application) |
| E4 | `POST /postings/{posting_id}/applications` (applicant) | `{"notice_acknowledged": true, "notice_version": str}` | 201 `{"application_id", "posting_id", "applicant_id", "stage": "Applied", "applied_at", "jurisdiction"}` | 401 `not_signed_in`; 403 `forbidden`; 422 a body that is not a JSON object (FastAPI list); 404 `posting_not_found` with `posting_id`; 422 `notice_not_acknowledged` with `posting_id` and the current `notice`; 409 `already_applied` with `posting_id` and `application_id`; 409 `posting_closed` with `posting_id`. Order (S-7 R7, S-17 §4): 401, 403, bad body 422, then 404, then `notice_not_acknowledged`, then `already_applied`, then `posting_closed`, so an applicant who has already applied but did not acknowledge the notice gets 422 | AC-1 to AC-4 (Given: an application at Applied) |
| E5 | `POST /applications/{application_id}/stage` (recruiter) | `{"to_stage": "Applied" \| "Screened" \| "Interview" \| "Offer" \| "Rejected" \| "Withdrawn"}` | 200 `{"application_id", "posting_id", "applicant_id", "stage"}` | 401 `not_signed_in`; 403 `forbidden`; 422 missing, non-string or inexact stage name (FastAPI list); 404 `application_not_found` with `application_id`; 409 `invalid_transition` with `from_stage` and `to_stage`; 409 `erasure_pending` with `application_id` (S-9) | AC-1, AC-2, AC-3, AC-4 |
| E6 | `GET /postings/{posting_id}/pipeline` (recruiter) | none | 200 `{"posting_id", "stages": {"Applied": [ids], "Screened": [...], "Interview": [...], "Offer": [...], "Rejected": [...], "Withdrawn": [...]}}`, ids in creation order; all six keys always present, also for a posting with no applications or an unknown id; applications being erased are left out (S-9 D6) | 401 `not_signed_in`; 403 `forbidden` | AC-1 to AC-4, AC-8 |
| E7 | `GET /postings/{posting_id}/ranked` (recruiter) | none | 200 list of `{"application_id", "fit_score": int \| null, "meets_minimum": bool \| null, "flag": "Does not meet minimum" \| null, "missing_required": [str]}`, ranked by INV-13; unscored applications last with nulls and `[]` | 401 `not_signed_in`; 403 `forbidden`; 404 `posting_not_found` with `posting_id` | AC-6, AC-7, AC-8 |

Status codes used by these endpoints: 200, 201, 401, 403, 404, 409, 422, 429. `tests/api/` has at
least one test per AC and per error code.

### 3.4 Support admin observability (added 2026-12-01)

An IT or support admin (role `support_admin`) watches every agent run across the system. This is
story S-19 (`docs/design/S-19.md`, AC-35 to AC-37), not part of S-1 or S-3: the team approved it on
2026-12-01 (ledger entry 93). A support admin
can only read this view; every other endpoint answers 403 for the role, as before.

| # | Method and path | Query | Success | Errors | Rules |
| --- | --- | --- | --- | --- | --- |
| E8 | `GET /admin/workflow-runs` (support admin) | all optional: `workflow` (`document`, `posting_change`, `erasure`, `stage_changed` or `notification`); `status` (`running`, `paused`, `done`, `failed`, `rejected` or `cancelled`); `since` (ISO 8601 date-time: runs started at or after it); `limit` (1 to 200, default 50) | 200 `{"summary": {"runs_by_status": {"running", "paused", "done", "failed", "rejected", "cancelled": int}, "queued_jobs": int}, "agents": [{"workflow", "step", "attempts", "ok", "retry", "reject", "needs_review", "approved", "refused": int, "avg_ms", "max_ms": int \| null}], "runs": [{"run_id", "workflow", "subject_id", "status", "current_step", "reason", "started_at", "finished_at", "duration_ms", "steps": [{"step", "state", "attempts", "error", "started_at", "finished_at", "duration_ms"}], "attempts": [{"step", "attempt", "status", "error", "started_at", "finished_at", "duration_ms"}]}]}` | 401 `not_signed_in`; 403 `forbidden`; 422 a bad query value (FastAPI list) | INV-16 |

- `summary` and `agents` count every run that matches `workflow` and `since` (all statuses);
  `runs` also applies `status` and `limit`, newest first. `queued_jobs` counts the `jobs` rows of
  those runs. `agents` has one row per workflow step that has at least one attempt, in workflow
  order; `avg_ms` and `max_ms` are over those attempts.
- `steps` lists every step of the run's workflow in order, with `state` one of `passed` (last
  attempt `ok`), `approved` (a reviewer approved it), `retrying` (last attempt `retry` and the run
  is still running), `failed` (last attempt `retry` and the run has ended), `rejected`,
  `needs_review`, `refused`, `queued` (the run's current step, not yet attempted) or
  `not_reached`. `attempts` is that step's number of attempts; the times are the first attempt's
  start and the last attempt's finish; `duration_ms` is the sum of its attempts' durations.
- Never returned: a step's `output` and `input_hash` (they can hold or point to personal data),
  and applicant names. A run is identified by `run_id` and `subject_id` only.

The portal shows E8 at `/admin/workflows` (support admin only), colour-coded by `state`, with the
state's name always written next to the colour.

#### Agent health (added 2026-12-01)

Approved by X on 2026-12-01 together with its default thresholds (ledger entry 95).

| # | Method and path | Query | Success | Errors | Rules |
| --- | --- | --- | --- | --- | --- |
| E9 | `GET /admin/health` (support admin) | none | 200 `{"checked_at", "overall": "healthy" \| "degraded" \| "down", "dependencies": [{"name", "status", "detail"}], "agents": [{"workflow", "step", "status", "reason", "attempts_last_window": int, "failure_rate": float \| null, "last_success_at": str \| null, "oldest_due_seconds": int \| null, "depends_on": [str]}]}` | 401 `not_signed_in`; 403 `forbidden` | INV-17 |

- **Dependencies**, in this order, each `up`, `degraded`, `down` or `not_configured`:
  `database` (`SELECT 1`); `scanner` (ClamAV `PING`, timeout `HEALTH_PING_TIMEOUT_SECONDS`, 2);
  `storage` (bytes used against the limit: `degraded` at `STORAGE_WARN_PERCENT`, `down` at 100%);
  `worker` (`down` when a due, unclaimed job has waited more than `HEALTH_MAX_QUEUE_WAIT_SECONDS`,
  300; `degraded` when a claimed job's lock has expired); `llm` (`not_configured` while no provider
  is wired in, Q-13).
- **Agents**: one row per step of every registered workflow, in workflow order. Over the last
  `HEALTH_WINDOW_MINUTES` (60), with failures counted as attempts with status `retry`:
  - `down`: a dependency in `depends_on` is `down`, or the step's last
    `HEALTH_DOWN_AFTER_FAILURES` (5) attempts in the window all have status `retry`;
  - `degraded`: `failure_rate` is at least `HEALTH_DEGRADED_FAILURE_RATE` (0.2), or the step's
    oldest due, unclaimed job has waited more than `HEALTH_MAX_QUEUE_WAIT_SECONDS`;
  - `idle`: no attempts in the window and no due job;
  - `healthy`: otherwise.
  `reason` says which rule decided, in words. `depends_on` is `scanner` and `storage` for
  `security_scan`, `storage` for `intake` and `extraction`, and empty for the rest.
- `overall` is the worst of the agents and the dependencies, counting `idle` and
  `not_configured` as healthy.
- The thresholds are settings (`settings.py`), read from the environment, with the defaults above.

The portal shows E9 at the top of `/admin/workflows`, colour-coded, with the status written out.

### 3.3 Spec layer

Request bodies are Pydantic models with strict strings (`MoveStageBody`, `PostingBody`,
`LoginBody`), so a wrong type, a missing field or an unknown stage name is refused with 422 before
any logic runs. The apply body is read by `apply_body` (`api.py`), which accepts any JSON object or
no body and answers 422 otherwise. Responses are plain dicts built from frozen dataclasses
(`Application`, `RankedEntry`), without FastAPI response models.

**The tables in §3.2 and §3.4 are the contract** for every success field, error code and error
body. `docs/openapi.json` is FastAPI's generated description: it names the paths, the request
models and the success status, but it lists only FastAPI's own 422 (also on GET routes, where it
cannot happen), not our 401, 403, 404, 409 or 429 errors; it shows success bodies as untyped
objects; and it shows no request body for E4, because `apply_body` reads the raw body so that no
body at all is accepted. Where the two differ, this file wins (contract check 2026-11-28, findings
1 to 3 and 10, answered by Abraham Eapen 2026-12-05).

## 4. Decisions

- Where data lives and why PostgreSQL: `docs/adr/0001-postgresql-for-data-and-job-queue.md`.
- Where the stage rule is enforced: `docs/adr/0002-stage-rule-in-backend-code.md`.
- The architecture and quality attributes: `docs/architecture.md`.
