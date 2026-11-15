# Agent design doc AG-9: Sweeper (erasure)

**Story:** S-9. **Owner:** Abraham. **LLM:** no.
**Status:** designed only. Contract: `docs/design/architecture.md` §4.1. See also `docs/design/S-9.md`.

## 1. Problem
Applicants wonder whether their resume stays on file (E-20), and right to erasure is a proposal scope item. The workflow adds new places personal data can sit.

## 2. Scope
Delete every row and stored object for an application, cancel its running workflows, and leave one anonymized audit record.

## 3. Non-goals
- No backups (named as a limit in the report); no partial erasure.

## 4. Interface
`jobsboard.agents.erasure.ErasureAgent`, `name = "erasure"`. Input `ErasureInput{application_id, request_id}`. Output `ErasureReport{rows_deleted: int, objects_deleted: int, jurisdiction, seconds_taken: float}`.

## 5. Data
Deletes the `applications` row (cascading to documents, findings, skills, scores, notifications about it, workflow runs and steps, jobs), objects under `quarantine/` and `clean/` for its documents, and the LLM cache entries. Writes `audit_log` (subject_hash, jurisdiction, legal entity, time taken) and completes `erasure_requests`.

## 6. Rules
- **R1.** Storage deletes first, then one database transaction; a storage error is `retry`.
- **R2.** Done within `ERASURE_MAX_MINUTES` of the request; past it, the run alerts (AC-15).
- **R3.** Running workflows for the application are cancelled (architecture R6, AC-33).
- **R4.** The audit record holds no personal data, only a salted hash (AC-34).
- **R5 (idempotent).** A second run on an erased application deletes nothing and returns zero counts.

## 7. Edge cases
- A file still in `quarantine/` (refused or not yet scanned); a workflow paused for review; a recruiter viewing the application during erasure.

## 8. Decisions (D) and open questions (OQ)
- D1. `ERASURE_MAX_MINUTES` defaults to 5 (proposal). It is a product promise; the legal limit is "without undue delay" (Art 17(1)), at the latest one month per the ICO (G-3 in `compliance-sources.md`).
- OQ-1 (Q-10). Retention days for the scheduled erasure of closed postings. Stop and ask.

## 9. Acceptance tests
AC-15 and AC-34 in `tests/test_s9_erasure.py` (not yet written), each run for UK, EU and OTHER; AC-33 in `tests/test_s18_workflow.py`.
