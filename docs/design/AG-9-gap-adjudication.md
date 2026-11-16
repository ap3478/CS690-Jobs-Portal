# Gap check adjudication: AG-9 (Sweeper)

Each question from `AG-9-gap-check-reply.md` is marked **Real gap** (then decided in `AG-9.md`) or **Answered**. Section references are to the revised `AG-9.md`. Adjudicated by Claude Code (Claude Opus 5.5) on 2026-11-16, for review by Aditya Pothuri. Decisions taken by Aditya in the session are marked **(Aditya)**.

| # | Verdict | Resolution in AG-9.md |
| --- | --- | --- |
| 1 | Real gap | §4 Built on: statuses; R5 returns `ok` with counts. |
| 2 | Real gap | §4 Built on: `ctx.storage`; own transaction; `datetime.now(UTC)`; `cancel_runs_for_subject` imported. |
| 3 | Real gap | §4 Built on: one subject per call, commits on its own, returns the count. |
| 4 | Real gap | §5: by `subject_id`; document ids are unique UUIDs. |
| 5 | Real gap | §4 Built on: `(subject_id, outputs)`; `subject_exists(session, subject_id)`. |
| 6 | Answered | Conductor R6, already built; §4 restates it. |
| 7 | Real gap | §9 and S-9 §9: build files listed; skips removed with Aditya's approval. |
| 8 | Real gap | §5: no other table references an application or document. |
| 9 | Real gap | S-9 R3: none. |
| 10 | Real gap | §5: one application per document. |
| 11 | Real gap | §5: declared and enforced by PostgreSQL. |
| 12 | Real gap | §5: any status. |
| 13 | Real gap | §4: with the trailing slash. |
| 14 | Real gap | §4 and R1: `StorageError` or `OSError`; none found is 0. |
| 15 | Real gap | D2 and S-9 D6 **(Aditya)**: uploads refused while pending. |
| 16 | Real gap | R7: every row, counted first. |
| 17 | Real gap | R7: this attempt only. |
| 18 | Real gap | R7: `completed_at − requested_at`, `datetime.now(UTC)`. |
| 19 | Real gap | §5: from the request row (copied at request time); strings. |
| 20 | Real gap | S-9 §5 and D2: HMAC-SHA256 of the prefixed application id; `ERASURE_HASH_KEY`. |
| 21 | Real gap | S-9 §5 and R4: columns listed. |
| 22 | Real gap | §5: unique `request_id`. |
| 23 | Real gap | R5: from the request row. |
| 24 | Real gap | R1 and R4: exception type only. |
| 25 | Real gap | R1: `FOR UPDATE`, PostgreSQL; a timeout is an exception, a failed attempt. |
| 26 | Real gap | §4 Built on: not caught; a failed attempt. |
| 27 | Real gap | R5: steps (2) and (3) still run when pending. |
| 28 | Real gap | S-9 §5, D8 **(Aditya)**: `pending` and `done` only; `alerted_at`; email and new runs. |
| 29 | Answered | S-9 R6: one pending request per application. |
| 30 | Real gap | §3: Sweeper does not read it; the worker's deadline check (S-9 D8 **(Aditya)**). |
| 31 | Real gap | §7 and S-9 D6 **(Aditya)**: 404 from the request on. |
| 32 | Real gap | §3: no reviewer queue. |
| 33 | Real gap | D3 **(Aditya)**: built now. |
