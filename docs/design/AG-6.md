# Agent design doc AG-6: Gauge (scoring)

**Stories:** S-4, feeds S-3. **Owner:** Ketan. **LLM:** no.
**Status:** designed only. Contract: `docs/design/architecture.md` §4.1. Ranking itself follows `docs/design/S-3.md`.

## 1. Problem
Recruiters need a 0–100 fit score with matched and missing skills (S-4), and S-3's ranked list needs it.

## 2. Scope
Compute the fit score and matched/missing lists for one application against its posting.

## 3. Non-goals
- No ranking logic beyond calling `rank_applicants` (S-3); no automatic rejection.

## 4. Interface
`jobsboard.agents.scoring.ScoringAgent`, `name = "scoring"`; pure logic in `jobsboard.domain.scoring`.
- Input: `Skills` plus the posting's required and preferred skills.
- Output `Score`: `fit_score: int`, `matched_required`, `missing_required`, `matched_preferred`, `missing_preferred` (sorted tuples), `meets_minimum: bool`, `scorer_version: str`.

## 5. Data
Upserts `scores` for the application.

## 6. Rules
- **R1.** `required_part = matched_required / |required|` (1.0 if none); `preferred_part` likewise.
- **R2.** `fit_score = round(100 × (W_REQ × required_part + W_PREF × preferred_part))`, weights 0.7 and 0.3 (A-11).
- **R3.** `meets_minimum` is true exactly when `missing_required` is empty (S-3 R1, A-5).
- **R4.** Deterministic: same input, same output, no I/O in the domain function.

## 7. Edge cases
- A posting with no required and no preferred skills (score 100).
- Rounding at .5 (Python's `round`, documented).

## 8. Decisions (D) and open questions (OQ)
- D1. Weights are settings, tuned on a separate 2 to 3 posting set only.
- OQ-1 (Q-6). Tie order in the ranked list. Do not build anything that depends on this. Stop and ask.

## 9. Acceptance tests
AC-9 in `tests/test_s4_scoring.py` (not yet written); AC-6 to AC-8 un-skipped once scores exist. Contract tests in `tests/agents/test_ag6_scoring.py`.
