# Architecture: stage-agent workflow

**Status:** designed for the final submission; not built. Source: `docs/plans/implementation_plan_v2.md` §3 and §4. Stories: S-18 (workflow), with S-8, S-15, S-16, S-17, S-4, S-3, S-2, S-5 and S-9 running through it.

## 1. Problem
Milestone 1 handles an application in one request with an in-memory store. The final scope adds file upload, a security scan, a compliance check, skill extraction and scoring, and erasure. Done in one request, a slow or failing step (virus scanner down, LLM timeout) would lose the application or block the recruiter, and nobody could see where it stopped.

## 2. Scope
- A small **orchestrator**, named the **Conductor**, that runs **stage agents** in a fixed order, records every step, retries temporary failures, stops on a rejection, and pauses for a person's review.
- Three workflows: the document workflow, the posting-change workflow and the erasure workflow (§4).
- The portal (FastAPI, Jinja2 server-rendered pages with plain forms, no JavaScript; `docs/design/portal.md`, D1 decided 2026-11-16) that starts workflows and reads their results, and a recruiter-only workflow page (S-18).

## 3. Non-goals
- No workflow framework or message broker (Celery, Temporal, Airflow, Kafka). PostgreSQL is the queue.
- No agent decides an outcome. Agents rank, flag, redact or refuse a file; only a recruiter moves a stage (proposal non-goal; EU GDPR Art 22(1) and UK GDPR Arts 22A–22C, see `compliance-sources.md`).
- The S-1 status pipeline is not an agent. A recruiter's move is a direct, synchronous call that answers 200 or 409 at once; a successful move then starts a one-step notification workflow.
- No split of storage by region, no SSO (A-4).

## 4. Interface

### 4.1 Agent contract (`jobsboard.agents.base`)
- `AgentStatus(str, Enum)`: `ok`, `retry`, `reject`, `needs_review`.
- `AgentResult[Out]` (Pydantic): `status`, `output: Out | None`, `reason: str | None`.
- `Agent[In, Out]` protocol: `name: str`; `run(input: In, ctx: AgentContext) -> AgentResult[Out]`. `AgentContext` gives the agent its adapters (storage, scanner, OCR, LLM) and settings, never a database session for another agent's tables.
- Every agent is **idempotent**: running it twice on the same input gives the same output and no duplicate side effects. Agents write with upserts.
- Agents never write the audit log. The orchestrator records each step.

### 4.2 Workflows (`jobsboard.orchestrator.workflows`)
Plain data, so adding or removing a stage is a one-line change.

```
DOCUMENT_WORKFLOW = [intake, security_scan, extraction, compliance,
                     skill_extraction, scoring, notification]       # explanation added when S-12 is in
                     # subject: the document id, one run per upload (S-8 D5); built so far:
                     # [intake, security_scan, extraction]
POSTING_CHANGE_WORKFLOW = [skill_extraction, scoring]               # per application on the posting
ERASURE_WORKFLOW = [erasure]
STAGE_CHANGED_WORKFLOW = [notification]
```

```
 upload ─▶ [AG-1 Intake] ─▶ [AG-2 Security scan] ─▶ [AG-3 Extraction] ─▶ [AG-4 Compliance]
                                                                              │
     [AG-8 Notification] ◀─ [AG-6 Scoring] ◀─ [AG-5 Skill extraction] ◀──────┘
                                  └─▶ [AG-7 Explanation] (stretch)
 erasure request ─▶ [AG-9 Erasure] ─▶ audit record
```

| Agent | Doc | LLM? | Owner |
| --- | --- | --- | --- |
| 1 Porter (intake) | `AG-1.md` | No | Abraham |
| 2 Sentinel (security scan) | `AG-2.md` | No | Abraham |
| 3 Scribe (extraction) | `AG-3.md` | No (OCR stretch) | Abraham |
| 4 Warden (compliance) | `AG-4.md` | Rules; LLM classifier stretch | Aditya |
| 5 Scout (skill extraction) | `AG-5.md` | Yes, or rules | Ketan |
| 6 Gauge (scoring) | `AG-6.md` | No | Ketan |
| 7 Narrator (explanation) | `AG-7.md` | Yes (stretch, S-12) | Ketan |
| 8 Herald (notification) | `AG-8.md` | No | Aditya |
| 9 Sweeper (erasure) | `AG-9.md` | No | Abraham |

### 4.3 Orchestrator (`jobsboard.orchestrator`)
- `start(kind: WorkflowKind, subject_id: str) -> RunId`.
- `run_inline(run_id)`: runs every step synchronously; used by tests so they need no worker.
- Worker: `python -m jobsboard.worker` loops, claims a due job with `SELECT … FOR UPDATE SKIP LOCKED`, runs the agent, saves the step, queues the next step.
- `approve(run_id, reviewer)` / `refuse(run_id, reviewer)` for runs paused at `needs_review`.
- `cancel_runs_for_subject(subject_id)`: marks a subject's unfinished runs `cancelled`; Sweeper (AG-9) calls it before deleting, because a run paused at review has no queued job for R6 to catch.

### 4.4 Portal
- Sign-in (Phase 0 step 5): `POST /auth/login`, `POST /auth/logout`, `GET /auth/me`; email and password (argon2), an HttpOnly session cookie, sessions stored as a hash and expiring after 8 hours. Roles: recruiter, applicant, hiring manager, and since 2026-12-01 support admin (S-19). No public sign-up: HR creates accounts (`python -m jobsboard.seed`, `python -m jobsboard.users`). Signed out → 401 `not_signed_in`; wrong role → 403 `forbidden`. Sign-in attempts are limited (`login-limit.md`, A-22): 3 failures in a row lock an address for 15 minutes, 429 `too_many_attempts` with `Retry-After`.
- The portal's pages (`docs/design/portal.md`, built 2026-11-17) live in `src/jobsboard/web/` and are added to the same app; they call the endpoint functions below in process and share the session cookie.
- `GET /applications/{id}/workflow` (recruiter only): each step's name, status, attempts, last error and timings (S-18), for runs whose subject is the application or one of its documents (S-8 D5).
- `POST /workflow-runs/{run_id}/approve` and `POST /workflow-runs/{run_id}/refuse` (recruiter only; added 2026-11-16, S-18): approve or refuse a run held for review (R4). Signed out 401; other roles 403; an unknown run, or a document run whose application is being erased (S-9 D6), 404 `run_not_found`; a run that is not paused 409 `{"error": "run_not_paused", "run_id", "status"}`. Any body is ignored. 200 returns the run as the workflow page shows it (after approve `running`, and the worker carries on; after refuse `rejected`); the step records the recruiter's account id as `reviewed_by`. Two reviewers at once: the Conductor locks the run, so the second gets 409. Tests: `tests/test_s18_review.py`.
- `GET /admin/workflow-runs` and `GET /admin/health` (support admin only; added 2026-12-01, S-19, `backend-design.md` §3.4 E8 and E9): every run with each step's state, attempts and timings, and each agent's health and its services'. Read only; never a step's output or input hash. Shown on the portal page `/admin/workflows`. Health is computed on read (ADR 0003).
- Applicant and recruiter views show a rejection reason ("file refused: failed security scan") and a "needs review" badge.

### 4.5 Deployment (Docker Compose)
Everything runs in Docker Compose (`compose.yaml`); PostgreSQL is hosted in Docker, not installed on the host.

| Service | Image | Role | Data |
| --- | --- | --- | --- |
| `db` | `postgres:18.4` | The database and the job queue (D1); databases `jobsboard` and `jobsboard_test` | volume `pgdata` |
| `clamd` | `clamav/clamav-debian:1.5.3` | ClamAV for Sentinel (AG-2) | volume `clamav-db` (signatures) |
| `migrate` | built from `Dockerfile` | Runs `alembic upgrade head`, then exits | — |
| `app` | built from `Dockerfile` | The portal and JSON API | volume `storage` (uploaded files) |
| `worker` | built from `Dockerfile` | The Conductor's worker | volume `storage` |

`app` and `worker` start after `db` is healthy and `migrate` has finished; `worker` also waits for `clamd`. Inside Compose they reach the database at `db:5432` and ClamAV at `clamd:3310`. For local development and tests the database is published on `127.0.0.1:5433` and ClamAV on `127.0.0.1:3310`. Uploaded files stay on local disk in the `storage` volume (2 GiB total, 10 MB per file, A-12); there is no cloud storage.

## 5. Data
| Table | Key columns | Notes |
| --- | --- | --- |
| `offices` | id, name, country, legal_entity, transfer_basis | Seed data: New York (US HQ), London (GB), Dublin (IE) (A-8, S-17). `country` may be empty (AC-30). The jurisdiction is worked out from the country when an application is made (AG-4 R1), not stored; `transfer_basis` waits on Q-11. |
| `users` | id, email, password_hash, display_name, role, manager_id, office_id | Role is `recruiter`, `applicant` or `hiring_manager`. Email stored lower-case; argon2 hash. |
| `sessions` | token_hash, user_id, created_at, expires_at | Only the SHA-256 of the cookie token; deleted on sign-out or when found expired. |
| `postings`, `posting_skills` | office_id, title, description, level, location, status; skill, normalized, kind | S-6. |
| `applications` | posting_id, applicant_id, stage, jurisdiction, compliance_profile_version, notice_ack_at, lawful_basis, llm_allowed, retention_until | Jurisdiction frozen at apply time (S-17). |
| `documents` | application_id, filename, content_type, size, sha256, storage_key, scan_status, scan_engine_version, extracted_text, redacted_text, extraction_method | LLM agents read `redacted_text` only. |
| `compliance_findings` | document_id, kind, action, reviewed_by | Kind only, never the value. |
| `application_skills`, `scores`, `notifications` | see agent docs | Agent outputs. |
| `workflow_runs` | id, workflow, subject_id, status, current_step, reason, started_at, finished_at | `status`: running, paused, done, failed, rejected, cancelled (D5). `subject_id` has no foreign key (D5). |
| `workflow_steps` | run_id, step, attempt, status, input_hash, output JSON, error, started_at, finished_at | Unique on (run_id, step, attempt). |
| `jobs` | run_id, step, run_after, attempts, locked_by, locked_until | The queue. |
| `erasure_requests`, `audit_log` | subject_hash, timestamps, status; actor, action, details | Survive erasure; salted hash only. |

Applicant data uses `ON DELETE CASCADE`. Workflow runs are the exception (D5): `workflow_runs.subject_id` has no foreign key, and Sweeper deletes an erased application's runs explicitly; `workflow_steps` and `jobs` cascade from their run.

## 6. Rules
- **R1 (order).** A run executes its workflow's steps in list order; a step starts only after the previous one returned `ok`.
- **R2 (retry).** `retry` re-queues the same step after a wait: 10 s after the first failed attempt, 60 s after the second. A step gets 3 attempts in total; after the third failed attempt the run is `failed` (dead letter) and shows on the workflow page (AC-31). An agent that raises an exception counts as a `retry`.
- **R3 (reject).** `reject` ends the run; the reason is shown to the applicant and the recruiter.
- **R4 (review).** `needs_review` pauses the run. Approve continues with the next step (AC-32); refuse ends it.
- **R5 (idempotency).** A step whose (run_id, step) already has an `ok` output is skipped.
- **R6 (erasure safety).** Before every step the orchestrator checks the subject still exists. If it was erased, the run is `cancelled` and no step runs (AC-33).
- **R7 (no outcome).** No agent writes `applications.stage`. The recruiter sees the full application, not only the score, so their involvement is meaningful (UK GDPR Art 22A(1)(a); EU GDPR Art 22(1); `compliance-sources.md`).
- **R8 (LLM boundary).** Only AG-4 (stretch), AG-5 and AG-7 may call the `LLMClient`, and only with `redacted_text`. LLM calls are mocked in CI.

## 7. Edge cases
- Two workers claim the same job (prevented by `SKIP LOCKED` and `locked_until`; a lock past `locked_until` is reclaimable).
- A worker dies mid-step: the lock expires and the step re-runs; idempotency (R5) makes this safe.
- A posting's skills change while a document run is in flight: the posting-change run waits until the document run is done or failed.
- An erasure request while a run is paused for review: the run is cancelled (R6).

## 8. Decisions (D) and open questions (OQ)
- D1. PostgreSQL is the queue; no broker. Tests use the inline runner; one integration test uses a real worker.
- D2. The agent contract (`AgentResult`, Pydantic I/O) and the orchestrator API are frozen at the end of Phase 0 so the three members can build agents in parallel against fakes.
- D3. Backoff and attempt counts are constants in `settings.py`, not per agent.
- D4 (2026-11-15). The Conductor builds each step's input: every step in a workflow definition has an input builder that receives the run's subject id and the stored outputs of the earlier steps (`ok` or approved). No agent reads another agent's tables to find its input.
- D5 (2026-11-15). Runs store a plain `subject_id` (an application or a posting) with no foreign key, so a run can be marked `cancelled` after its subject is erased (R6); Sweeper deletes the runs afterwards. R2 means 3 attempts in total with waits of 10 s and 60 s; the earlier "5 min" could never be reached under AC-31's 3-attempt limit. A run status `rejected` covers an agent's `reject` and a reviewer's refusal.
- D6 (2026-12-01, S-19). IT and support watch the workflow through a separate read-only role, `support_admin`; review decisions stay with recruiters.
- OQ-1 (Q-14). Who is told when a file is refused? Do not build anything that depends on this. Stop and ask.
- OQ-2 (Q-12). Who may open the original file across jurisdictions before Interview? Do not build anything that depends on this. Stop and ask.

## 9. Acceptance tests
`tests/test_s18_workflow.py`: AC-31 and AC-32 pass since 2026-11-16 (their Given setup written then; the applicant uploads, per S-8 R5, and fake adapters reach the run through `ctx`); AC-33 passes since 2026-11-16 (S-9 and AG-9 built). AC-31 `test_ac31_scan_unavailable_fails_after_three_attempts`, AC-32 `test_ac32_review_approved_continues_to_ranking`, AC-33 `test_ac33_erasure_cancels_running_workflow`. Each agent also has contract tests (see its AG doc). The Conductor's own rules R1–R6 are tested with dummy agents in `tests/test_conductor.py`.
