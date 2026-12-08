# ADR 0002: The stage rule is enforced in backend code, backed by a database check

**Status:** accepted (Milestone 1, S-1 D2 and D4; extended in the final phase; recorded as an ADR
2026-11-28).

## Context

S-1's core rule is that an application moves one stage forward at a time or to Rejected, and
anything else is refused with 409 naming both stages (S-1 R1, R2; INV-3). The page shows only the
allowed next stages in its drop-down, but anyone can call the API without the page, and the
worker and scripts also touch applications. The rule has to hold for every caller, give a clear
error the page and the API can show, and stay easy to change when Q-3 (moves out of Offer) or Q-4
(who may withdraw) are answered. Concurrent moves of the same application must not both pass.

## Options

| Option | Data integrity | Clear errors (ease of use) | Ease of change |
| --- | --- | --- | --- |
| A. Only in the page (drop-down shows allowed stages) | None for API callers: any stage can be written | Good in the page only | Easy |
| B. **In backend code: one transition table (`pipeline._ALLOWED`) checked by `move_stage`, with a row lock; the database checks only that the stage name is valid** | Holds for every API and portal caller; DB rejects unknown names from any caller | 409 with `from_stage` and `to_stage`, the same in API and page | One dict to edit; unit-testable without a database |
| C. In the database: a trigger that compares old and new stage | Holds even for direct SQL | Errors arrive as database exceptions that must be mapped back to 409 | Trigger code in a migration; harder to test and to read |

## Decision

Option B. The transition table lives in `src/jobsboard/pipeline.py`, `move_stage` checks it and
raises `InvalidTransition`, the API and the portal turn that into 409, the store locks the row
for the move, and PostgreSQL's `ck_applications_stage` check keeps the stage one of the six names
(INV-1). Decided in Milestone 1: the S-1 design doc puts the rule in `jobsboard.pipeline` (D2, D4), and
Abraham Eapen approved the S-1 plan built on it (LEDGER entry 9, commit `537d708`). It was kept in
the final phase when the store moved to PostgreSQL. The team made the call
in Milestone 1 (confirmed 2026-12-08). Claude Code drafted the options table.

## Consequences

- Easier: the rule is in one place and is tested without a database (`tests/test_s1_*`), and
  through the API (`tests/api/`); adding Withdrawn (S-10) was a one-line change to the table plus
  a migration for the check; the page and the API give the same error.
- Harder: a script that updates `applications.stage` with direct SQL can still skip a stage; only
  the stage name is checked by the database. Every writer must go through `move_stage`.
- Cost later: if other services ever write to the database directly, the rule will need to move
  into the database (option C) or behind a single service that owns the table.
