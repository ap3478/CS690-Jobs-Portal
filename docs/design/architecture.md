# Architecture: stage-agent workflow

**Status:** designed for the final submission; not built. Source: `docs/plans/implementation_plan_v2.md` §3 and §4. Stories: S-18 (workflow), with S-8, S-15, S-16, S-17, S-4, S-3, S-2, S-5 and S-9 running through it.

## 1. Problem
Milestone 1 handles an application in one request with an in-memory store. The final scope adds file upload, a security scan, a compliance check, skill extraction and scoring, and erasure. Done in one request, a slow or failing step (virus scanner down, LLM timeout) would lose the application or block the recruiter, and nobody could see where it stopped.

## 2. Scope
- A small **orchestrator**, named the **Conductor**, that runs **stage agents** in a fixed order, records every step, retries temporary failures, stops on a rejection, and pauses for a person's review.
- Three workflows: the document workflow, the posting-change workflow and the erasure workflow (§4).
- The portal (FastAPI, Jinja2 + HTMX) that starts workflows and reads their results, and a recruiter-only workflow page (S-18).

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

### 4.4 Portal
- `GET /applications/{id}/workflow` (recruiter only): each step's name, status, attempts, last error and timings (S-18).
- Applicant and recruiter views show a rejection reason ("file refused: failed security scan") and a "needs review" badge.

## 5. Data
| Table | Key columns | Notes |
| --- | --- | --- |
| `offices` | id, name, country, legal_entity, jurisdiction, transfer_basis | US HQ, one UK and one EU office in seed data (A-8, S-17). |
| `users` | id, email, password_hash, display_name, role, manager_id, office_id | Role is Recruiter, Applicant or HiringManager. |
| `postings`, `posting_skills` | office_id, title, description, level, location, status; skill, normalized, kind | S-6. |
| `applications` | posting_id, applicant_id, stage, jurisdiction, compliance_profile_version, notice_ack_at, lawful_basis, llm_allowed, retention_until | Jurisdiction frozen at apply time (S-17). |
| `documents` | application_id, filename, content_type, size, sha256, storage_key, scan_status, scan_engine_version, extracted_text, redacted_text, extraction_method | LLM agents read `redacted_text` only. |
| `compliance_findings` | document_id, kind, action, reviewed_by | Kind only, never the value. |
| `application_skills`, `scores`, `notifications` | see agent docs | Agent outputs. |
| `workflow_runs` | id, kind, subject_id, status, started_at, finished_at | `status`: running, paused, done, failed, cancelled. |
| `workflow_steps` | run_id, step, attempt, status, input_hash, output JSON, error, started_at, finished_at | Unique on (run_id, step, attempt). |
| `jobs` | run_id, step, run_after, attempts, locked_by, locked_until | The queue. |
| `erasure_requests`, `audit_log` | subject_hash, timestamps, status; actor, action, details | Survive erasure; salted hash only. |

Applicant data uses `ON DELETE CASCADE`, including `workflow_runs` and `workflow_steps` for that application.

## 6. Rules
- **R1 (order).** A run executes its workflow's steps in list order; a step starts only after the previous one returned `ok`.
- **R2 (retry).** `retry` re-queues the same step with backoff 10 s, 60 s, 5 min. After the third failed attempt the run is `failed` (dead letter) and shows on the workflow page (AC-31).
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
- OQ-1 (Q-14). Who is told when a file is refused? Do not build anything that depends on this. Stop and ask.
- OQ-2 (Q-12). Who may open the original file across jurisdictions before Interview? Do not build anything that depends on this. Stop and ask.

## 9. Acceptance tests
`tests/test_s18_workflow.py` (not yet written): AC-31 `test_ac31_scan_unavailable_fails_after_three_attempts`, AC-32 `test_ac32_review_approved_continues_to_ranking`, AC-33 `test_ac33_erasure_cancels_running_workflow`. Each agent also has contract tests (see its AG doc).
