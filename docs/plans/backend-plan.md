# Backend plan for S-1 and S-3 (final milestone, handout 4c)

**Read this first.** The handout asks for this plan to be written in plan mode and committed
before the first backend build commit. This team built the backend earlier, during the final
phase, from `docs/plans/implementation_plan_v2.md` (approved before its first build commit,
`4839332`, 2026-11-15), so this file could not honestly come first. It was written on 2026-11-28
by Claude Code, after the build, from plan v2, the design docs and the git history: it is the
plan the build followed, restated in the shape the handout asks for (a How section and numbered
tasks naming AC and INV IDs from `docs/backend-design.md`), with each task's real commit. The
handout's "If your team already has a backend... do every step below that it does not already
meet" is the basis for doing it this way. **Team: say in FINAL.md that the ordering differs and
why, and record your own change to this plan below.**

## How

**Files.**
- Domain rules, no database: `src/jobsboard/pipeline.py` (S-1 stages, transition table,
  `move_stage`), `src/jobsboard/ranking.py` (S-3 `rank_applicants`).
- Tables and stores: `src/jobsboard/db/models.py` (`applications`), `db/postings.py` (`postings`,
  `posting_skills`), `db/scores.py` (`scores`), `auth/models.py` (`offices`, `users`, `sessions`),
  `db/stores.py` (`SqlApplicationStore`, same methods as the in-memory store), `db/engine.py`
  (`transaction()`).
- Schema: Alembic migrations `src/jobsboard/db/migrations/versions/0001` to `0019`.
- API: `src/jobsboard/api.py` (E2 to E7), `src/jobsboard/auth/web.py` (E1, role checks).
- Page: `src/jobsboard/web/routes.py` and `templates/recruiter_posting.html`, `_stage_form.html`.
- Tests: `tests/api/` (locked), `tests/test_s1_pipeline.py`, `tests/test_s3_*.py`,
  `tests/characterization/`, `tests/property/`.

**Data shapes.** `Application(application_id, posting_id, applicant_id, stage: Stage)` frozen
dataclass; `Candidate(application_id, skills, fit_score, applied_at)` and
`RankedEntry(application_id, fit_score, meets_minimum, flag, missing_required)`. JSON bodies as in
the contract table (`docs/backend-design.md` §3.2), errors as in §3.1.

**Database schema.** As `docs/backend-design.md` §1: `applications` with a stage CHECK, unique
(posting, applicant) and foreign keys; `scores` with a 0 to 100 CHECK and one row per
application; `users.email` unique and lower case; `posting_skills` unique per normalized skill.
PostgreSQL in Docker (ADR 0001). One transaction per request; the stage move locks the row.

**How the page calls the API.** The portal is server-rendered in the same FastAPI app. Its
routes call the API's endpoint functions in process (`api.change_stage`, `api.pipeline`,
`api.ranked`), inside their own transactions, and turn domain errors into HTML with the same
status codes (portal.md R1). There is no JavaScript and no second HTTP hop, so "connecting the
page" means the page and the JSON API share one code path; `contract-checker` checks that the
page reads only fields the contract returns and handles its error codes.

## Tasks

Each task is one bounded task: "Implement [IDs] from docs/backend-design.md. Change only [files].
Show me a plan and wait. Stop when [check] passes."

| # | Task | IDs | Files | Check | Commit |
| --- | --- | --- | --- | --- | --- |
| 1 | Stages, transition table and `move_stage` with the in-memory store; stage endpoint and pipeline view | AC-1 to AC-4, INV-3, INV-5 | `pipeline.py`, `api.py` | `pytest tests/test_s1_pipeline.py` | `bb06aba` (M1) and the M1 AC-2 to AC-4 commits |
| 2 | `applications` table, `SqlApplicationStore` with a row lock, one transaction per request | INV-1, INV-3, INV-4, INV-5 | `db/models.py`, `db/stores.py`, `db/engine.py`, migration `0001` | AC-1 to AC-4 pass against PostgreSQL | `4839332` |
| 3 | Accounts, sessions and recruiter-only stage moves and pipeline | INV-9, INV-11; AC-1 to AC-4 still pass | `auth/`, `api.py`, migration `0003` | `pytest tests/test_auth.py tests/test_s1_pipeline.py` | `18dbaf4` |
| 4 | Postings with skills | INV-10 | `postings.py`, `db/postings.py`, migration `0004` | `pytest tests/test_s6_*.py` | `f09c4ec` |
| 5 | Apply as yourself: applications point at real postings and users; one per posting | INV-2, INV-6, INV-7 | `applications.py`, `api.py`, migration `0005` | `pytest tests/test_s7_*.py` | `64eca36` |
| 6 | Stored fit scores | INV-8 | `scoring.py`, `db/scores.py`, migration `0006` | `pytest tests/test_s4_*.py` | `e663146` |
| 7 | `rank_applicants` and `GET /postings/{id}/ranked` (recruiter only; unscored last; Rejected left out) | AC-6, AC-7, AC-8, INV-8, INV-12 to INV-15 | `ranking.py`, `api.py` | `pytest tests/test_s3_ranking.py tests/test_s3_rules.py` | `5237cdb` |
| 8 | Withdrawn as a sixth, final stage; left out of the ranked list | INV-1, INV-3, INV-14 | `pipeline.py`, `api.py`, migration `0018` | `pytest tests/test_s10_*.py` | `a749a3b` |
| 9 | The page: ranked list, pipeline and Move form calling the API functions | AC-1, AC-3, AC-6, AC-8 (through the page) | `web/routes.py`, templates | `pytest tests/test_portal*.py` | `9fb8df2` |
| 10 | API acceptance tests for both stories and every contract error code, then lock them | AC-1 to AC-4, AC-6 to AC-8; 401, 403, 404, 409, 422, 429 | `tests/api/` | `pytest tests/api` | this milestone (tag `final-tests-locked`) |

## Changes to this plan

| # | Change | Why | Who | Date |
| --- | --- | --- | --- | --- |
| 1 | Equal fit scores are ordered by `applied_at`, earliest first, then by `application_id` (S-3 D5, INV-13; task 7) | Plan v2 left Q-6 open, so the order of equal scores, and so the top five, could change between two views of the same data | Aditya Pothuri (A-18) | 2026-11-16 |
