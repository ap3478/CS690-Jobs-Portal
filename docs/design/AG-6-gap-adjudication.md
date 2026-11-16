# Gap check adjudication: AG-6 (Gauge)

Each question from `AG-6-gap-check-reply.md` is marked **Real gap** (then decided in `AG-6.md`) or **Answered**. Section references are to the revised `AG-6.md`. Adjudicated by Claude Code (Claude Opus 5.5) on 2026-11-16, for review by Aditya Pothuri. Every decision follows from code already built or an existing rule; none needed a new decision from Aditya, and Q-6 was not settled.

| # | Verdict | Resolution in AG-6.md |
| --- | --- | --- |
| 1 | Real gap | §4 Built on: the agent contract spelled out. |
| 2 | Real gap | §4 Built on: the agent's own transaction; the Conductor records the step separately. |
| 3 | Real gap | §4 and §9: `document_workflow.py` holds the builder and the step list; build files named. |
| 4 | Real gap | §4: `current` copied from Scout's output. |
| 5 | Real gap | §4 Built on: only after `skill_extraction` returned `ok` (Conductor R1); Scout never skips by jurisdiction. |
| 6 | Real gap | §4: both ids copied from Scout's output. |
| 7 | Real gap | §4 Built on: `get_posting` through the application's `posting_id`. |
| 8 | Real gap | R6: `retry` "subject missing". |
| 9 | Real gap | R2: any stage and posting status are scored. |
| 10 | Answered | §3: postings cannot be edited; R1 restates it. |
| 11 | Real gap | §4 Built on: `score()` matches by `strip().casefold()`; names passed as given. |
| 12 | Real gap | §4 Built on: `score()` ignores repeats; no sorting. |
| 13 | Answered | R1: `score()` computes it (A-5). |
| 14 | Real gap | §4 Built on: `jobsboard.settings`, read at run time, monkeypatchable. |
| 15 | Real gap | §4 Built on: `save_score` stores `SCORER_VERSION`; the output uses the same constant. |
| 16 | Real gap | §4: `int`; field names match `Score`, plus `scorer_version`. |
| 17 | Real gap | R2: `datetime.now(UTC)`, timezone-aware. |
| 18 | Real gap | R3: the latest run's time; not compared. |
| 19 | Real gap | R5: left alone. |
| 20 | Real gap | R5: checked again under a lock with AG-5's `is_current`. |
| 21 | Real gap | §4: which fields are null and which empty. |
| 22 | Real gap | §4: Pydantic, `model_dump(mode="json")`. |
| 23 | Answered | S-4 §4 (`Score`): posting order; §4 restates it. |
| 24 | Real gap | R4: not caught; the Conductor counts the exception (R2). |
| 25 | Real gap | R6: logger, level, fields. |
| 26 | Real gap | §4 and §9: the six steps; the fixture described. |
| 27 | Real gap | §9: skips removed with Aditya's approval (AGENTS.md). |
| 28 | Answered | §3: no endpoint change; S-4 §4 already shows the row. |
