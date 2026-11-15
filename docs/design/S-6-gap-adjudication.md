# Gap check adjudication: S-6

Each question from `S-6-gap-check-reply.md` is marked **Real gap** (then decided in `S-6.md`, or added to §8 as an open question) or **Answered** (naming where it is answered). Section references are to the revised `S-6.md`. Adjudicated by Claude Code (Claude Opus 5.5) on 2026-11-15, for review by Aditya Pothuri.

**Stale input.** Questions 1 and 45 quote `AGENTS.md` as saying "no databases in Milestone 1". That line was removed in PR #2 (commit `e923f38`, 2026-11-14); the subagent was given the copy of `AGENTS.md` loaded when the session started. The final phase uses PostgreSQL.

| # | Verdict | Resolution in S-6.md |
| --- | --- | --- |
| 1 | Answered | The rule is gone from `AGENTS.md` (see above); §4 "Built on": PostgreSQL in Docker. |
| 2 | Real gap | §4 Built on: SQLAlchemy 2.0 (already approved in `requirements.txt`). |
| 3 | Real gap | §4 Built on and §5: Alembic migration `0004`. |
| 4 | Real gap | §4 Built on: `JOBSBOARD_DATABASE_URL`; tests use `jobsboard_test`, migrated and seeded by `conftest.py`, isolated by unique ids. |
| 5 | Real gap | §4 Built on: postings have no in-memory store. |
| 6 | Real gap | §4 Built on: `offices` table, text ids such as `"uk-lon"`. |
| 7 | Real gap | §4: `office_name` is `offices.name`, not null. |
| 8 | Real gap | §4 Built on: `python -m jobsboard.seed`; `conftest.py` seeds the test database. |
| 9 | Real gap | §7: `country` is null. AC-30 belongs to S-17 (named). |
| 10 | Real gap | §4: `office_id` is a string; a wrong type is FastAPI's 422; an unknown id is 404 `office_not_found`. |
| 11 | Real gap | §4: `PostingDraft` holds stripped, de-duplicated values including `office_id`. |
| 12 | Real gap | §4: `make_draft(...)` validates. |
| 13 | Real gap | §4: trimmed first spellings, de-duplicated. |
| 14 | Real gap | §4: `normalize_skills` does no length or count checks; `make_draft` does, knowing the field. |
| 15 | Real gap | §4: attributes are the constructor arguments. Message text is not part of the interface. |
| 16 | Real gap | `PostingClosed` removed from S-6; S-7 owns "posting not open". `OfficeNotFound` added. |
| 17 | Real gap | §5: stripped values are stored. |
| 18 | Real gap | §5: `len()` code points, inclusive. |
| 19 | Real gap | §5 and D7: an error, `"item K: empty"`. |
| 20 | Real gap | §5 and §7: counted as sent, before removing repeats. |
| 21 | Real gap | R2: neither. |
| 22 | Real gap | R3: the preferred list's spelling; the first in preferred order; after removing repeats. |
| 23 | Real gap | D6: field order, first problem only, 422 before the office 404. |
| 24 | Real gap | D7 lists every reason string. |
| 25 | Real gap | D7: the list's name; the index is in the reason. |
| 26 | Real gap | §4: skill lists default to `[]`; `null` and non-string items are FastAPI's 422; extra fields ignored. |
| 27 | Real gap | §5: line breaks only in `description`; control characters nowhere. |
| 28 | Real gap | §4 Built on: session cookie; `CurrentUser`, `require_role`. |
| 29 | Real gap | §4 Built on: `"recruiter"`; one role per user. |
| 30 | Real gap | R1: any posting. |
| 31 | Real gap | §4 Built on: exact 401 and 403 bodies. |
| 32 | Real gap | §4 Built on: 401/403 come before body validation. |
| 33 | Real gap | §5: the signed-in user's id; stored, never returned. |
| 34 | Real gap | §4 (`+00:00`, microseconds kept) and D8 (injectable clock). |
| 35 | Real gap | D5: ascending. |
| 36 | Real gap | §4: any unknown or malformed id is 404. |
| 37 | Real gap | §4: no `Location` header. |
| 38 | Real gap | D4 (not recorded) and R7 (one conditional update). |
| 39 | Real gap | §7: titles may repeat. |
| 40 | Real gap | R6: one transaction. |
| 41 | Real gap | §5: text with CHECK constraints, for both. |
| 42 | Real gap | §5: primary key `(posting_id, kind, position)`, unique `(posting_id, normalized)`. |
| 43 | Real gap | §5: `timestamptz`. |
| 44 | Real gap | §9: command, free port, Docker assumed running, schema from `conftest.py`. |
| 45 | Real gap | §9 names the files the build task may change. (The rule quoted is still in `AGENTS.md`.) |
| 46 | Real gap | §3: nothing beyond `closed_at`. A-5 is applied by R2. |

Totals: 45 real gaps, all decided in `S-6.md`; 1 answered. No new open question.
