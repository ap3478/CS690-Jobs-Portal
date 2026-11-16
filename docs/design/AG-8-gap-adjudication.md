# Gap check adjudication: AG-8 (Herald)

Each question from `AG-8-gap-check-reply.md` is marked **Real gap** (then decided in `AG-8.md`) or **Answered**. Section references are to the revised `AG-8.md`. Adjudicated by Claude Code (Claude Opus 5.5) on 2026-11-16, for review by Aditya Pothuri. S-5 D1 to D3 were decided by Aditya before the check; no question needed a new decision from him.

| # | Verdict | Resolution in AG-8.md |
| --- | --- | --- |
| 1 | Real gap | §9: one task with S-5; build files listed; ends when AC-10 and the contract tests pass. |
| 2 | Real gap | §9: built after this design step is merged, with Aditya's approval of the build plan. |
| 3 | Real gap | §9: removed with Aditya's approval. |
| 4 | Real gap | §9: it exists; it applies through the API and reads `GET /me/notifications`. |
| 5 | Real gap | §4 Built on: PostgreSQL. |
| 6 | Real gap | §4: `dict[str, str]`, required; keys per kind. |
| 7 | Real gap | §4: `filename` is in `file_refused`'s data. |
| 8 | Real gap | §4 and §5: a string, CHECK in the database, `ValueError` for an unknown kind. |
| 9 | Real gap | §4 and R1: only `erasure_done` uses `user_id`; the others derive recipients from the application. |
| 10 | Real gap | §4: 32-hex UUID. |
| 11 | Real gap | §4 and D1: the run is queued in the same transaction (`start_in`), so no event is left without a run. |
| 12 | Real gap | §4: `start_in(session, workflow, subject_id, *, now)`. |
| 13 | Real gap | §4: in the apply transaction; `applied` then `new_application`; two runs. |
| 14 | Real gap | §4: unchanged signature; reads the document and posting; the run is queued in the agent's transaction. |
| 15 | Real gap | §4: every document belongs to an application (S-8). |
| 16 | Real gap | §4 and §7: only when it becomes refused; never twice. |
| 17 | Real gap | §4: `application_id = None`; no event for retention. |
| 18 | Real gap | §5: accounts are never deleted by erasure. |
| 19 | Real gap | R5: the Conductor cancels; Herald does nothing. |
| 20 | Real gap | §4: recipients after R2, the same on a re-run. |
| 21 | Real gap | §4: captured when emitted; postings cannot be renamed. |
| 22 | Real gap | R2: read when Herald runs; `users.manager_id`. |
| 23 | Real gap | §5: Alembic `0014`, the next free number. |
| 24 | Real gap | §5: types, nullability and defaults listed. |
| 25 | Real gap | §5: foreign key `ON DELETE CASCADE`. |
| 26 | Real gap | §5: `ON DELETE CASCADE`. |
| 27 | Real gap | §5: intended (S-5 R4). |
| 28 | Real gap | §5: changed to `ON DELETE CASCADE`, so the unique key always holds. |
| 29 | Real gap | §5: type, foreign key, nullability, no backfill; S-9's request sets it, Sweeper clears it (in this task). |
| 30 | Real gap | §5: indexes listed. |
| 31 | Real gap | §4 Built on and R3: `jobsboard.documents.REFUSAL_MESSAGES`; fallback `file refused`. |
| 32 | Real gap | R3: no quoting; 32-hex request id. |
| 33 | Real gap | §4 Built on and R2: `created_by` is never null; a recruiter cannot apply. |
| 34 | Real gap | R1: `erasure_done` goes to the requester only, who is the applicant. |
| 35 | Real gap | R1: only `created_by`. |
| 36 | Answered | S-5 §4: `GET /me/notifications`; §2 now points to it. |
| 37 | Real gap | §4 Built on: an exception is a failed attempt; 3 attempts, 10 s and 60 s. |
