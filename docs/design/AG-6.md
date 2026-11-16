# Agent design doc AG-6: Gauge (scoring)

**Stories:** S-4, feeds S-3. **Owner:** Aditya (this clone; originally Ketan). **LLM:** no.
**Status:** built 2026-11-16; the contract tests pass, including the six-step workflow test. Revised 2026-11-16 to match what is built (S-4's scoring functions and score store). Gap-checked 2026-11-16: `AG-6-gap-check-reply.md`, `AG-6-gap-adjudication.md`. Contract: `docs/design/architecture.md` §4.1. Ranking itself follows `docs/design/S-3.md`.

## 1. Problem
Recruiters need a 0–100 fit score with matched and missing skills (S-4), and S-3's ranked list needs it. S-4 built the pure scoring function, the `scores` table and the read endpoint; nothing yet writes a score from a resume.

## 2. Scope
The sixth step of the document workflow, after Scout (AG-5): score the application from Scout's skills against its posting and store the score.

## 3. Non-goals
- No new scoring rules: S-4 §6 R1 to R6 (`jobsboard.scoring.score`) are the rules.
- No ranking logic and no tie order (Q-6); no automatic rejection or stage change (`architecture.md` R7).
- No re-scoring when weights change or a posting changes (S-4 §3; postings cannot be edited, S-6 OQ-1; `POSTING_CHANGE_WORKFLOW` not built).
- No notification step (AG-8 comes later). No change to the read endpoint: `GET /applications/{id}` already shows the stored `scores` row (S-4 §4).

## 4. Interface
**Built on:**
- **The agent contract** (`jobsboard.agents.base`; AG-1 §4): synchronous `run(input, ctx) -> AgentResult[Out]`; statuses `ok`, `retry`, `reject`, `needs_review`; Pydantic input and output, stored by the Conductor with `model_dump(mode="json")`. An exception from `run` is a failed attempt (Conductor R2).
- **Transactions:** the agent opens its own `transaction()` for its reads and the write; the Conductor records the step separately.
- **Input builders** (`architecture.md` D4) in `jobsboard.orchestrator.document_workflow`, which lists the six steps: `intake`, `security_scan`, `extraction`, `compliance`, `skill_extraction`, `scoring`. Gauge runs only after `skill_extraction` returned `ok` (Conductor R1).
- **S-4's `jobsboard.scoring.score(required, preferred, found, *, w_req, w_pref) -> Score`:** matches by `strip().casefold()` and ignores repeats and empty entries in `found`; returns the four lists in the posting's order, `fit_score: int` (0–100) and `meets_minimum` (no required skill missing, A-5). `SCORER_VERSION` constant.
- **`jobsboard.db.scores.save_score(session, application_id, score, *, w_req, w_pref, now)`:** insert or replace; it stores `SCORER_VERSION`, the weights and `scored_at = now()` itself.
- **Settings** `jobsboard.settings.W_REQ = Fraction("0.7")`, `W_PREF = Fraction("0.3")` (A-11), read as module attributes when `run` executes (tests may monkeypatch them).
- **The posting's skills:** `jobsboard.db.postings.get_posting(s, posting_id)` (`required_skills`, `preferred_skills`), reached through the application's `posting_id`.
- **The current-resume check:** AG-5's helper `is_current(s, application_id, document_id)` (AG-5 R6).

`jobsboard.agents.scoring.ScoringAgent`, `name = "scoring"`.
- Input `ScoringInput` (Pydantic): `document_id`, `application_id`, `current: bool`, `skills: list[str]`; the builder copies `document_id`, `application_id` and `current` from the `skill_extraction` output and takes `skills` as its `Skill.name` values.
- Output `ScoreResult` (Pydantic): `application_id`, `scored: bool`, `fit_score: int | None`, `matched_required`, `missing_required`, `matched_preferred`, `missing_preferred` (`list[str]`, posting order), `meets_minimum: bool | None`, `scorer_version: str | None`. Not scored: `fit_score`, `meets_minimum` and `scorer_version` are `None` and the four lists are empty.

## 5. Data
None new. Writes the application's `scores` row through `save_score` (S-4 §5, migration 0006).

## 6. Rules
- **R1 (rules).** Reads the posting's required and preferred skills and calls `score(required, preferred, skills, w_req=settings.W_REQ, w_pref=settings.W_PREF)` with Scout's names as given: S-4 R1 to R6 apply unchanged, including `meets_minimum` (A-5) and exact rounding. The posting is used as it is now (it cannot change after Scout ran).
- **R2 (store).** Saves with `save_score(..., now=lambda: datetime.now(UTC))` in one transaction; the endpoint then shows it (S-4 §4). Any stage and any posting status are scored: a score is information, never an outcome.
- **R3 (idempotent).** The same skills and posting give the same score; `save_score` replaces the row, so a re-run leaves one row (its `scored_at` is the latest run's; tests do not compare it).
- **R4 (no outcome).** Never writes `applications.stage` and never rejects. Database errors are not caught (the Conductor counts the exception as a failed attempt, R2).
- **R5 (not current).** When `current` is false, or `is_current` is false when checked again inside the write transaction after locking the application row (a newer resume became clean after Scout ran), store nothing, leave any existing score alone, and return `ok` with `scored = false`.
- **R6 (missing data, privacy).** The application or posting missing (erased meanwhile): `retry` with reason `subject missing`; the Conductor cancels the run (R6). Logs (logger `jobsboard.agents.scoring`, INFO) give the application id and document id, and `fit_score` and `meets_minimum` when scored, or `not current`.

## 7. Edge cases
- A posting with no required and no preferred skills: score 100 (S-4 §7).
- No skills found: 0, 30, 70 or 100 depending on which kinds the posting has (S-4 §7).
- Scout ran on an older resume after a newer one: R5.

## 8. Decisions (D) and open questions (OQ)
- D1. Weights are settings, tuned on a separate 2 to 3 posting set only (A-11).
- OQ-1 (Q-6). Tie order in the ranked list: answered 2026-11-16 by A-18 (earliest applied first, then application id), applied in S-3 D5. Gauge does not depend on it.

## 9. Acceptance tests
AC-9 (S-4) already passes using `save_score` directly. Contract tests `tests/agents/test_ag6_scoring.py`, written in the design step and skipped until the build (skips removed with Aditya's approval, AGENTS.md): R1 to R6 and §7, and a document-workflow test that a US employee's DOCX resume, uploaded to an application for a `us-nyc` posting requiring `Java` and preferring `Kubernetes`, runs through all six steps to a stored score. AC-32 (S-18) also needs S-3's ranked-list endpoint and stays skipped until it exists. Build files: `agents/scoring.py` and `orchestrator/document_workflow.py`.
