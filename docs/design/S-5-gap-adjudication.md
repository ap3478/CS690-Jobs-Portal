# Gap check adjudication: S-5 (applying does not notify my current manager)

Each question from `S-5-gap-check-reply.md` is marked **Real gap** (then decided in `S-5.md` or `AG-8.md`) or **Answered**. Section references are to the revised docs. Adjudicated by Claude Code (Claude Opus 5.5) on 2026-11-16, for review by Aditya Pothuri. D1 to D3 were decided by Aditya before the check; no question needed a new decision from him.

| # | Verdict | Resolution |
| --- | --- | --- |
| 1 | Real gap | Status line: the filter lives in Herald (AG-8 R2); files in AG-8 §9. |
| 2 | Real gap | Status line and §9: one build task covers S-5 and Herald's four events. |
| 3 | Real gap | §5 and AG-8 §9: yes, `requester_id` in the same task. |
| 4 | Real gap | R4: the database cascade; nothing new in Sweeper for it. |
| 5 | Real gap | §9: with Aditya's approval. |
| 6 | Real gap | §9: all of them. |
| 7 | Real gap | §4: an integer. |
| 8 | Real gap | §4: ISO 8601 UTC, `+00:00`, microseconds. |
| 9 | Real gap | §4: descending. |
| 10 | Real gap | §4: exactly those four. |
| 11 | Real gap | §4: all, no pagination. |
| 12 | Real gap | §4: 200 with an empty list. |
| 13 | Real gap | §4 Built on: the existing `not_signed_in` body. |
| 14 | Real gap | §4: no application or posting id. |
| 15 | Real gap | R3: AG-8 R3. |
| 16 | Real gap | R3: AG-8 R3. |
| 17 | Real gap | R3: AG-8 R3 (with a period, unquoted). |
| 18 | Real gap | R3: fixed when written; postings cannot be renamed. |
| 19 | Answered | S-6: postings cannot be deleted; R3 restates it. |
| 20 | Real gap | AG-8 R3: 32-hex. |
| 21 | Real gap | R1: the direct manager only. |
| 22 | Real gap | R4: the requester is always the applicant (S-9 R5). |
| 23 | Real gap | R1 and AG-8 R2: nothing written; one INFO log line with counts only. |
| 24 | Real gap | R1: asynchronous, in Herald's workflow. |
| 25 | Answered | Accounts are not deleted (S-9 §3); the id is removed either way. |
| 26 | Real gap | AG-8 §7: removed, so nothing is written. |
| 27 | Real gap | AG-8 R2: a recruiter cannot apply (Q-16). |
| 28 | Real gap | AG-8 §4 Built on: `postings.created_by`, never null. |
| 29 | Real gap | §4 Built on: it exists, nullable. |
| 30 | Real gap | §4 Built on: `erasure_requested_at` set. |
| 31 | Real gap | AG-8 §5: `notifications.application_id`. |
| 32 | Real gap | R4: none for retention. |
| 33 | Real gap | R4: read and cleared in Sweeper's one transaction. |
| 34 | Real gap | AG-8 §5: no backfill. |
| 35 | Answered | No notifications exist before this build; R1 restates it. |
| 36 | Real gap | AG-8 §9: built after this design step is merged and the build plan approved. |
