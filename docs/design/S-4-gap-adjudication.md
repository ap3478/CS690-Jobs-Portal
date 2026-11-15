# Gap check adjudication: S-4

Each question from `S-4-gap-check-reply.md` is marked **Real gap** (then decided in `S-4.md`, or added to §8 as an open question) or **Answered** (naming where it is answered). Section references are to the revised `S-4.md`. Adjudicated by Claude Code (Claude Opus 5.5) on 2026-11-15, for review by Aditya Pothuri.

| # | Verdict | Resolution in S-4.md |
| --- | --- | --- |
| 1 | Real gap | §4 Built on and §5: a real PostgreSQL table (migration `0006`); `ON DELETE CASCADE` serves erasure (AG-9). |
| 2 | Real gap | §4: `jobsboard.db.scores.save_score(...)`, in this story's scope; Gauge calls it. |
| 3 | Real gap | §4 Built on and Status: applications exist (S-1, S-7); postings come from S-6, built first. |
| 4 | Real gap | §4: `SCORER_VERSION = "s4-v1"` in `jobsboard.scoring`. |
| 5 | Real gap | §4: `isoformat()` of UTC, `+00:00`, microseconds kept. |
| 6 | Real gap | §4 and D2: the endpoint returns `weights` and `scorer_version`. |
| 7 | Real gap | §3: no automatic re-scoring; the score stays until Gauge runs again. |
| 8 | Real gap | §5: `settings.py` exists; the weights are constants, not from the environment. |
| 9 | Real gap | §5: checked exactly (fractions) at import, `SettingsError`; `score()` also raises `ValueError`. |
| 10 | Real gap | §4: weights are passed to `score()`; the domain module does not read settings. |
| 11 | Real gap | R2 and D1: exact fractions. |
| 12 | Real gap | R4: kept once, first position and spelling; counted once. |
| 13 | Real gap | R4: counts only as required. |
| 14 | Real gap | §4: the stripped spelling. |
| 15 | Real gap | §4: posting skills only; empty `found` entries are ignored. |
| 16 | Real gap | §4: the value as given; checked before computing; the first, required then preferred. |
| 17 | Real gap | §4: any iterable of strings; a single `str` raises `TypeError`. |
| 18 | Real gap | R6: matching happens in the case-folded text; positions are not mapped back. |
| 19 | Real gap | R6: Unicode `str.isalnum()`, plus `_`. |
| 20 | Real gap | R6: every occurrence is tried. |
| 21 | Real gap | R6: whitespace runs match any whitespace, including line breaks. |
| 22 | Real gap | R6 gives each example: "C++" is found in "C+++" (accepted), ".NET" is not found in "ASP.NET", "C#" is found in "C#,". |
| 23 | Real gap | §4: it strips, and raises `InvalidSkill` for an empty posting skill. |
| 24 | Real gap | D5: in `jobsboard.scoring`, part of this story; Scout calls it. |
| 25 | Real gap | §4 Built on (via S-6 §4): session cookie, `require_role`, exact 401 and 403 bodies. |
| 26 | Real gap | §4: any recruiter, any application. |
| 27 | Real gap | §4: 403, including for their own application. |
| 28 | Real gap | §4: string ids; unknown or malformed → 404. |
| 29 | Real gap | §4 Built on: S-1's existing 404 body. |
| 30 | Real gap | §4 Built on: S-1's five stages. |
| 31 | Real gap | D4: empty on purpose. |
| 32 | Real gap | §9: a team member removes the skip; AC-9 is the acceptance check. |
| 33 | Real gap | §9: unit tests for R1 to R6 and §7 in the build task. |
| 34 | Real gap | §9 names the files the build task may change. |
| 35 | Real gap | §4: tests call `save_score` directly; it is a function, not an endpoint (D3). |

Totals: 35 real gaps, all decided in `S-4.md`. No new open question.
