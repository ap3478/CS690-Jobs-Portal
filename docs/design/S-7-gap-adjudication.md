# Gap check adjudication: S-7

Each question from `S-7-gap-check-reply.md` is marked **Real gap** (then decided in `S-7.md`, or added to §8 as an open question) or **Answered** (naming where it is answered). Section references are to the revised `S-7.md`. Adjudicated by Claude Code (Claude Opus 5.5) on 2026-11-15, for review by Aditya Pothuri.

**Stale input.** Question 26 quotes `AGENTS.md` as saying "Milestone 1 has no databases". That line was removed in PR #2 (commit `e923f38`, 2026-11-14); the subagent was given the copy of `AGENTS.md` loaded when the session started. The final phase uses PostgreSQL.

| # | Verdict | Resolution in S-7.md |
| --- | --- | --- |
| 1 | Real gap | R7: 401, 403, 422, 404, then the 409s. |
| 2 | Real gap | R7: `already_applied`. |
| 3 | Real gap | R2: S-6 has no drafts, only `open` and `closed`. |
| 4 | Real gap | R2: `status = "open"`. |
| 5 | Real gap | §4: any JSON object is ignored; invalid JSON or a non-object is FastAPI's 422; `notice_acknowledged` is ignored until S-16. |
| 6 | Real gap | §4: `posting_id` in the body is ignored too. |
| 7 | Real gap | §4: no Content-Type required. |
| 8 | Real gap | §4: unknown or malformed id → 404 (ids are strings). |
| 9 | Real gap | §4: `uuid4().hex` string. |
| 10 | Real gap | §4: `isoformat()` of UTC, `+00:00`, microseconds kept. |
| 11 | Real gap | §4 Built on (via S-6 §4): exact 401 and 403 bodies. |
| 12 | Real gap | §4: no `Location` header. |
| 13 | Real gap | §4: signed out → 401. |
| 14 | Real gap | §4: current title; postings cannot be edited yet. |
| 15 | Real gap | §4: closed postings are listed; postings cannot be deleted (S-6 §3). |
| 16 | Real gap | D5: ascending. |
| 17 | Real gap | §4: not paginated. |
| 18 | Real gap | §4: `AlreadyApplied` carries `application_id`. |
| 19 | Real gap | §4: `PostingNotFound` from S-6, outside `ApplyError`. |
| 20 | Real gap | §4: `jobsboard.applications.apply(...)` and `applications_of(...)`. |
| 21 | Real gap | §4 Built on lists the `jobsboard.pipeline` names; `ApplicationRepository` stays there. |
| 22 | Real gap | §4: injectable clock. |
| 23 | Real gap | §4 Built on: session cookie (sign-in exists since Phase 0 step 5, not S-6); §3 explains A-4. |
| 24 | Real gap | §4 Built on: seeded applicants, e.g. `applicant.uk@example.com`. |
| 25 | Real gap | §4 Built on: `users` table, `uuid4().hex` string ids. |
| 26 | Answered | The rule is gone from `AGENTS.md` (see above); §5 names migration `0005` (Alembic). |
| 27 | Real gap | Not in memory: §5 unique constraint in PostgreSQL; R6. |
| 28 | Real gap | §5: `created_at` exists since migration `0001`. |
| 29 | Real gap | R6: the loser reads the winner's id after the constraint refuses it. |
| 30 | Real gap | §5: only development and test databases exist. |
| 31 | Real gap | D1: S-10 decides. |
| 32 | Real gap | R4: the pipeline view is unchanged. |
| 33 | Real gap | §7: always empty for now. |
| 34 | Real gap | §3: phone use applies to the later pages. |
| 35 | Real gap | D4: part of the S-7 build task, approved by Aditya Pothuri. |
| 36 | Real gap | §9: a team member removes it (AGENTS.md). |
| 37 | Real gap | §9: the build task adds unit tests for §6 and §7. |
| 38 | Real gap | §9 names the files the build task may change. |

Totals: 37 real gaps, all decided in `S-7.md`; 1 answered. No new open question beyond OQ-1 (Q-16).
