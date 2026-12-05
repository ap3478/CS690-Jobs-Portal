# Agent design doc AG-9: Sweeper (erasure)

**Story:** S-9. **Owner:** Aditya (this clone; originally Abraham). **LLM:** no.
**Status:** built 2026-11-16; contract tests pass. Revised 2026-11-16 to match what is built. Gap-checked 2026-11-16: `AG-9-gap-check-reply.md`, `AG-9-gap-adjudication.md`. Contract: `docs/design/architecture.md` §4.1. See also `docs/design/S-9.md`.

## 1. Problem
Applicants wonder whether their resume stays on file (E-20), and right to erasure is a proposal scope item. An application's personal data now sits in many tables, three storage areas and in workflow runs that point at documents without a foreign key (architecture D5).

## 2. Scope
The single step of the `erasure` workflow: delete every stored object and row for one application, cancel its documents' unfinished runs, record one anonymous audit record, and mark the request done.

## 3. Non-goals
- No backups (named as a limit in the report); no partial erasure; no erasure of the account, postings or other applications.
- No LLM cache to delete: none exists (AG-5 D3). No reviewer queue to clear: the workflow page is the only review list.
- The deadline and retention checks are the worker's (S-9 D7, D8), not Sweeper's; Sweeper does not read `ERASURE_MAX_MINUTES`.

## 4. Interface
**Built on:**
- **The agent contract** (`jobsboard.agents.base`): synchronous `run(input, ctx: AgentContext) -> AgentResult[Out]`; statuses `ok`, `retry`, `reject`, `needs_review`; Pydantic input and output. `ctx.storage` is the storage instance (`None` → `retry` "no storage configured"); the agent opens its own `jobsboard.db.engine.transaction()`; the clock is `datetime.now(UTC)`. An exception from `run` (a database error, for example) is a failed attempt; Conductor R2 allows 3 attempts, then the run fails.
- **The Conductor:** `cancel_runs_for_subject(subject_id) -> int` (one subject per call; commits on its own; already makes a cancelled run execute nothing further, R6). Input builders take `(subject_id, outputs)`; `subject_exists(session, subject_id) -> bool`.
- **Storage:** `delete_prefix(prefix) -> int` (objects deleted; 0 if none); it raises `StorageError` or `OSError` on failure. Keys are `uploads/<application_id>/<document_id>`, `quarantine/<application_id>/<document_id>`, `clean/<application_id>/<document_id>` (S-8); prefixes are passed with the trailing slash.
- **S-9's tables** `erasure_requests` and `erasure_audit` (migration `0012`), and `applications.erasure_requested_at`.

`jobsboard.agents.erasure.ErasureAgent`, `name = "erasure"`.
- Workflow `ERASURE_WORKFLOW = [erasure]` in `jobsboard.orchestrator.erasure_workflow` (imported by the API and the worker, like the document workflow); subject: the erasure request id; `subject_exists`: the request row exists. Input builder: `ErasureInput{request_id}` from the subject id.
- Output `ErasureReport{request_id, rows_deleted: int, objects_deleted: int, jurisdiction: str, seconds_taken: float}`.

## 5. Data
Reads the `erasure_requests` row (`application_id`, `jurisdiction`, `legal_entity`, `subject_hash`, `origin`, `requested_at`). Deletes, for that application:
- every workflow run (any status) whose `subject_id` is one of its document ids (their `workflow_steps` and `jobs` cascade); document ids are 32-hex UUIDs, unique across all subjects. Not deleted: notification runs (S-5, AG-8), whose subject is a notification event id; they hold only that id and a recipient count, and their event row goes with the application (S-9 R3, OQ-4, recorded 2026-12-05);
- the `applications` row, which cascades (declared `ON DELETE CASCADE`, enforced by PostgreSQL) to `documents`, `compliance_findings`, `application_skills`, `skill_extractions`, `scores`, and (since S-5, 2026-11-16) `notification_events` and `notifications`. No other table references an application or a document (S-3 ranks on the fly);
- the objects under `uploads/<application_id>/`, `quarantine/<application_id>/` and `clean/<application_id>/`. Documents belong to one application only (S-8).

Writes one `erasure_audit` row (unique `request_id`) and sets the request's `status = "done"`, `completed_at`, and `application_id = null`. This is Sweeper's own table, not the Conductor's step history, so architecture §4.1 ("agents never write the audit log") is kept.

## 6. Rules
- **R1 (order).** (1) Read the request; (2) cancel each document's unfinished runs (again, in case one started before the freeze); (3) delete the three storage prefixes; (4) one transaction: lock the application row (`SELECT … FOR UPDATE`, PostgreSQL), count the rows that will go (runs, steps, jobs, documents, findings, skills, extractions, scores, notification events and notifications, the application), delete the runs, delete the application, write the audit record, complete the request. A storage error returns `retry` with reason "storage error: <exception type>"; after 3 failed attempts the run fails, the request stays `pending`, and the worker's deadline check takes over (S-9 D8).
- **R2 (time).** Done within `ERASURE_MAX_MINUTES` of the request in normal operation (the worker polls every few seconds).
- **R3 (cancel).** Unfinished document runs are cancelled before anything is deleted (architecture R6, AC-33).
- **R4 (anonymous).** The audit record holds only the request id, the origin, the keyed subject hash, the jurisdiction, the legal entity, the two times, `seconds_taken` and the counts (AC-34). Logs give the request id, the counts and exception types only, never storage paths.
- **R5 (idempotent).** If the request is already `done`, return its stored counts from the audit record and touch nothing. If the request is pending but the application no longer exists, still run steps (2) and (3) (a no-op if nothing is left), then complete the request and write its audit record from the request row, with zero row count.
- **R6 (late writers).** A document step still executing elsewhere when Sweeper deletes either committed first (its rows are deleted with the rest) or finds its rows gone: its writes fail on the foreign keys or its subject check, and the Conductor records nothing further for a cancelled run.
- **R7 (counts).** `rows_deleted` counts every row deleted in step (4), counted before deleting in the same transaction; `objects_deleted` counts the objects deleted in this attempt's step (3) (objects removed by an earlier failed attempt are not counted); `seconds_taken = completed_at − requested_at`.

## 7. Edge cases
- A file still in `uploads/` or `quarantine/` (refused, or not yet scanned).
- A workflow paused for review (cancelled by R3).
- A recruiter viewing the application during erasure (hidden from the request on, S-9 D6).
- Storage unavailable: retried, then failed with the request still pending (S-9 D8).
- An application with no documents: nothing to cancel or delete in storage; one audit record.

## 8. Decisions (D) and open questions (OQ)
- D1. `ERASURE_MAX_MINUTES` defaults to 5 (proposal). It is a product promise; the legal limit is "without undue delay" (Art 17(1)), at the latest one month per the ICO (G-3 in `compliance-sources.md`).
- D2 (2026-11-16). Storage before the database (R1), so a failure never leaves files with no row pointing at them unnoticed: the request stays pending and is retried. Uploads are refused while pending (S-9 D6), so no file can land after step (3).
- D3 (answers OQ-1; decided by Aditya Pothuri 2026-11-16). The retention trigger is built now, in the worker (S-9 D7); Sweeper treats a retention request like any other.

## 9. Acceptance tests
AC-15 and AC-34 in `tests/test_s9_erasure.py`, each run for UK, EU and OTHER; AC-33 in `tests/test_s18_workflow.py`. Contract tests `tests/agents/test_ag9_erasure.py`, written in the design step and skipped until the build (skips removed by the build with Aditya's approval): R1 and R3 to R7 and §7.
