# FINAL.md: Internal Jobs Board Portal (CS 690 final milestone)

> **DRAFT (2026-12-05).** Claude Code drafted the factual parts from the repository for Abraham
> Eapen (LEDGER entry 105). Every `[TEAM: …]` marker is a decision or a text that must come from
> the team; remove each marker once it is answered. Check each fact you sign off on.
> Owners: [TEAM: name who reviews each section — Aditya Pothuri, Ketan Verma, Abraham Eapen].

Team: Aditya Pothuri (`ap3478`), Ketan Verma (`kverma19863020`), Abraham Eapen (`AbrahamEapen`).
Repository: https://github.com/ap3478/CS690-Jobs-Portal.

## 1. Deliverables

| Deliverable | Files and tags |
| --- | --- |
| 1 Follow-up and scope | §3 of this file |
| 2 Backend design | `docs/backend-design.md` (data model §1, INV-1 to INV-17 §2, contract E1 to E9 §3, spec layer §3.3); `docs/openapi.json` (`make openapi`) |
| 2c Invariant table | §4 of this file |
| 3 Architecture and decisions | `docs/architecture.md`, `docs/architecture-diagram.png` (and `.svg`); `docs/adr/0001-postgresql-for-data-and-job-queue.md`, `0002-stage-rule-in-backend-code.md`, `0003-agent-health-computed-on-read.md` |
| 4a Agent setup | `AGENTS.md`, `CLAUDE.md`, `.claude/settings.json` (deny rules and the `PreToolUse` hook), `.claude/hooks/protect_locked_tests.py` (+ `tests/test_lock_hook.py`), `.claude/agents/test-writer.md`, `reviewer.md`, `contract-checker.md` |
| 4b API tests | `tests/api/` (23 tests), `evidence/final/api-red.txt`, tag `final-tests-locked` [TEAM: tag not on origin yet; LEDGER 86 names `71c9936`] |
| 4c, 4d Plan and build | `docs/plans/backend-plan.md`; prompts in `prompts/`; task commits in the plan's table; reviewer report `evidence/final/reviewer-report-s3.md` |
| 4f Green | `evidence/final/green.txt` |
| 5 Connect the page | `tests/characterization/test_data_module.py`, `evidence/final/characterization-after.txt`, `evidence/final/contract-check.md`, README "Try the story", `evidence/final/screens/` |
| 6 Test strength | `.coveragerc` (`fail_under = 80`) and the CI portal gate; `tests/property/test_stage_moves_property.py`; `setup.cfg` `[mutmut]`, `scripts/mutation.sh`; `evidence/final/coverage-backend.txt`, `coverage-frontend.txt`, `mutation-backend.txt` (and `mutation-backend-run1.txt`) |
| 7 Fresh clone | README "Run it", `requirements.txt` (exact pins), `.env.example`, `Makefile`, `evidence/final/fresh-clone.md`, tag `v1.0` and its release [TEAM: not yet made] |
| 8 Ledger | `LEDGER.md` (entries 1 to 115), `prompts/` |
| 10 Report | `docs/final-report.pdf` [TEAM: draft source in `report/FINAL_REPORT.md`] |
| 11 Slides | `docs/final-slides.pdf` (PR #66, LEDGER 113) |

## 2. Team roles

| Part | Led by | Reviewed by |
| --- | --- | --- |
| Backend design | Aditya Pothuri | Abraham Eapen and Ketan Verma |
| Backend build | Aditya Pothuri | Abraham Eapen and Ketan Verma |
| Connecting the page | Abraham Eapen| Ketan Verma|
| Test-strength work | Ketan Verma | Abraham Eapen |
| Report | Abraham Eapen | Ketan Verma and Aditya Pothuri |
| Presentation | Ketan Verma | Abraham Eapen and Aditya Pothuri |

Everyone worked with the agent (Claude Code, Claude Opus 5.5).

## 3. Milestone 2 follow-up and scope

### 3a. Milestone 2 follow-up

1. *"The Edit deny rule does not stop a shell write such as `sed -i` into `tests/acceptance/`, so
   add a Bash rule or a hook."* A `PreToolUse` hook on Bash,
   `.claude/hooks/protect_locked_tests.py`, refuses any shell command that names a locked test
   (`tests/api/`, `tests/test_s1_pipeline.py`, `tests/test_s3_ranking.py`) unless every part of it
   is read-only; 49 cases in `tests/test_lock_hook.py`. Commits `f868c20`, `9b55b3a` (LEDGER 89, 99).
2. *"A headless review that finds nothing tells you little, so have the reviewer list what it
   checked."* `.claude/agents/reviewer.md` now requires three sections, "What I checked",
   "Findings" and "Not checked". The first run under it: `evidence/final/reviewer-report-s3.md`
   (45 checked rows, 5 findings, 8 not checked; LEDGER 89, 98).

Carried forward unfinished:
- `tests/test_login_limit.py::test_attempts_while_locked_do_not_extend_it` failed once in the
  fresh-clone check (`assert 902 <= 901`) and passed 20 of 20 re-runs; recorded as flaky (WSL2
  clock), not changed (`evidence/final/fresh-clone.md`, LEDGER 92). [TEAM: decide.]
- Reviewer findings 1 (design edits in build commit `5237cdb`) and 5 (drifted line numbers in
  `docs/backend-design.md`) are open (LEDGER 102). [TEAM: answer.]
- [TEAM: anything else from Milestone 2.]

### 3b. Scope

| Story | ACs | Works today | Does not work |
| --- | --- | --- | --- |
| S-1 status pipeline | AC-1, AC-2, AC-3, AC-4 | Recruiter moves an application one allowed stage at a time from the portal; refused moves change nothing; data survives a restart (screens `s1-*-after-restart.png`) | [TEAM] |
| S-3 ranked applicants | AC-6, AC-7, AC-8 | Ranked list by fit score with "Does not meet minimum" flags, unscored last, Rejected and Withdrawn left out; data survives a restart (screens `s3-*.png`) | [TEAM] |

Extra stories built (each with acceptance tests and ledger entries): S-2, S-4 to S-19, plus the
portal (`docs/design/portal.md`) and the sign-in limit (`docs/design/login-limit.md`).
[TEAM: confirm the list and what does not work in each.]

## 4. Invariant table (2c)

Locations at commit `c187f2d`. Rules are in `docs/backend-design.md` §2.

| INV | Enforced in | Test that tries to break it |
| --- | --- | --- |
| INV-1 stage is one of six values | DB check `ck_applications_stage` (`db/models.py:39`, migration `0018`); `MoveStageBody.to_stage: Stage` (`api.py:151`) | `tests/api/test_error_codes.py::test_422_stage_move_inexact_name_screened_lowercase`, `::test_422_stage_move_unknown_stage_hired` |
| INV-2 new application at Applied | `SqlApplicationStore.create` (`db/stores.py:37`) | `tests/characterization/test_data_module.py::test_store_create_normal_starts_at_applied_with_a_32_char_hex_id`; `tests/api/conftest.py:92` |
| INV-3 only allowed moves | `_ALLOWED` (`pipeline.py:45`), `move_stage` (`pipeline.py:108`); row lock (`db/stores.py:76`) | `tests/api/test_s1_api.py::test_ac2_…`, `::test_ac4_…`; `tests/api/test_error_codes.py::test_409_stage_move_same_stage_invalid_transition`; `tests/property/test_stage_moves_property.py` |
| INV-4 refused request changes nothing | one transaction per request: `get_store` (`api.py:137`), `transaction()` (`db/engine.py:25`) | `tests/api/test_s1_api.py::test_ac2_…`, `::test_ac4_…`; every 401/403/404/409/422 test in `test_error_codes.py` compares the pipeline before and after |
| INV-5 one stage list at a time | primary key and one non-null `stage` column (`db/models.py:52`) | `tests/api/test_s1_api.py::test_ac1_…`, `::test_ac3_…`; `tests/property/test_stage_moves_property.py::test_inv3_inv5_random_stage_requests_keep_the_pipeline_consistent` |
| INV-6 one application per posting | unique `uq_applications_posting_applicant` (migration `0005`); `apply` (`applications.py:119`) | `tests/api/test_error_codes.py::test_409_second_apply_already_applied` |
| INV-7 application points at a real posting and user | foreign keys (migration `0005`) | `tests/characterization/test_data_module.py::test_store_create_bad_unknown_posting_raises_integrity_error` |
| INV-8 fit score 0 to 100, one per application | check `ck_scores_fit_score`, primary key (migration `0006`); `rank_applicants` (`ranking.py:57`) | `tests/test_inv_db_constraints.py::test_inv8_database_refuses_a_fit_score_outside_0_to_100` (−1 and 101), `::test_inv8_database_refuses_a_second_score_for_one_application`; in code, `tests/test_s3_rules.py::test_bad_fit_scores_are_rejected_not_clamped` |
| INV-9 unique email (lower case) | unique `users.email`, `ck_users_email_lower` (migration `0003`) | `tests/test_auth.py::test_hr_admin_refuses_duplicates_and_unknown_offices` |
| INV-10 posting skills unique after casefold | unique (`posting_id`, `normalized`) (migration `0004`); `normalized` is computed by `skill_key` (`postings.py:85`) | `tests/test_inv_db_constraints.py::test_inv10_database_refuses_a_second_row_with_the_same_normalized_skill`, `::test_inv10_api_stores_skills_equal_after_casefold_once`, `::test_inv10_api_refuses_a_skill_both_required_and_preferred`. Not enforced by the database: that `normalized` really is `skill.strip().casefold()` (a direct insert can store `JAVA` with `normalized = 'JAVA'`); LEDGER 106 |
| INV-11 recruiter only | `require_role` (`auth/web.py:96`) on `change_stage` (`api.py:183`), `pipeline` (`api.py:208`), `ranked` (`api.py:216`) | `tests/api/test_error_codes.py`: the three `test_401_*_signed_out` and three `test_403_*_as_applicant` tests |
| INV-12 flag exactly when a required skill is missing | `rank_applicants` (`ranking.py:82-83`) | `tests/api/test_s3_api.py::test_ac6_qualified_a_listed_above_flagged_b` |
| INV-13 order | sort key `order` (`ranking.py:85-88`); unscored tail in `ranked` (`api.py:216`) | `tests/api/test_s3_api.py::test_ac6_…`, `::test_ac7_qualified_ordered_b_c_a_by_fit_score`; `tests/test_s3_rules.py::test_ties_go_to_the_earliest_applicant_then_application_id`; `tests/test_mutation_survivors.py::test_ties_use_applied_at_even_when_the_later_applicant_has_the_smaller_id` |
| INV-14 every open application once | the query in `ranked` (`api.py:221-226`); `DuplicateApplication` (`ranking.py:59`) | `tests/api/test_s3_api.py::test_ac8_flagged_b_kept_and_stage_still_applied`; `tests/test_s3_rules.py::test_rejected_applications_are_left_out` |
| INV-15 reading the ranked list changes nothing | `ranked` only selects (`api.py:216`) | `tests/api/test_s3_api.py::test_ac8_flagged_b_kept_and_stage_still_applied` |
| INV-16 observability: support admin only, read-only | `require_role(Role.SUPPORT_ADMIN)` on `GET /admin/workflow-runs` (`api.py:298`); `orchestrator/observability.py` | `tests/test_admin_observability.py::test_signed_out_gets_401`, `::test_ac37_other_roles_get_403` |
| INV-17 health: support admin only, read-only | `GET /admin/health` (`api.py:329`); `orchestrator/health.py` | `tests/test_admin_health.py::test_signed_out_gets_401`, `::test_ac37_other_roles_get_403`, `::test_reading_health_changes_nothing` |

## 5. Changes to the API tests (4b) and to the plan (4c)

**Order of work.** The backend was built (2026-11-15 to 11-16, from
`docs/plans/implementation_plan_v2.md`) before the handout's tests-first API tests were written
(2026-11-28, `a8d385e`). The red runs in `evidence/final/api-red.txt` are therefore the locked
tests run against older commits: at `537d708` (before the S-1 API, 23 errors) and at `219ef0c`
(before `GET /postings/{id}/ranked`, 7 failed, 16 passed); LEDGER 86. The plan was likewise
restated after the build (`docs/plans/backend-plan.md`, first paragraph). [TEAM: one or two
sentences on why, in your words.]

**API-test review changes** (at least two, with SHAs):

| # | Change | Why | Commit |
| --- | --- | --- | --- |
| 1 | The test-writer's `tests/api/conftest.py` shadowed the root `conftest.py` and hid it with a module `__getattr__` and a plugin lookup; replaced by `tests/api/__init__.py`, both workarounds removed | Simpler, and nothing hidden in a locked folder (LEDGER 85) | `a8d385e` [TEAM: confirm, and say who reviewed] |
| 2 | [TEAM] | | |

**Plan change** (`docs/plans/backend-plan.md` "Changes to this plan" is still TODO):
[TEAM: the change you made and why. Candidates the plan names: the S-3 tie-break (A-18, S-3 D5),
or Withdrawn as a sixth stage (S-10).]

## 6. Characterization (5a, 5b) and contract check (5c)

**5a findings** (`tests/characterization/test_data_module.py`, 31 tests, `085954b`; recorded, not
fixed; LEDGER 81). [TEAM: mark each "intended" or "bug" with what you will do.]

| # | Finding | Decision |
| --- | --- | --- |
| 1 | `save()` writes any stage without the transition rule (INV-3 holds only because every caller goes through `move_stage`, ADR 0002) | [TEAM] |
| 2 | `api.pipeline` trusts its caller for the role (the route's dependency does the check) | [TEAM] |
| 3 | The in-memory store accepts blank ids | [TEAM] |
| 4 | In process, ranked entries mix tuple and list for `missing_required` | [TEAM] |

**5b swap.** None was needed: the portal already called the API's endpoint functions in process
(`docs/plans/backend-plan.md` "How the page calls the API"), so the data module's functions and
names did not change. The characterization tests re-run at `c559593` with the backend running
gave the same result (`evidence/final/characterization-after.txt`, LEDGER 88). No intended
changes to list.

**5c contract check.** 11 findings (`evidence/final/contract-check.md`, LEDGER 87): 7 fixed in
`892f10f` (1, 2, 4, 5, 6, 7, 8), 4 rejected with reasons (3, 9, 10, 11). Each answer is in
`docs/final/contract-check-answers.md` (LEDGER 100, 101). [TEAM: paste its table here, or keep the
link.]

## 7. Mutation score (6c) and traceability (6d)

**Mutation score:** 107 killed / 107 tested = **100%** at `98c8013`
(`evidence/final/mutation-backend.txt`). The first run at `085954b` scored 99 / 107 = 92.5%
(`evidence/final/mutation-backend-run1.txt`). Scope: `pipeline.py` and `ranking.py` only
(`setup.cfg`), not the API routes or the stores. The survivor set changed by one mutant between
identical runs, so the score is not fully repeatable (LEDGER 82).
[TEAM: two or three sentences on what the score says, in your words.]

Survivors from run 1, all killed by `tests/test_mutation_survivors.py` in `98c8013`:

| Mutant | Change | Killed by |
| --- | --- | --- |
| `ranking.InvalidFitScore.__init__` _1 | message → `None` | `test_errors_carry_a_readable_message` |
| `ranking.DuplicateApplication.__init__` _1 | message → `None` | `test_errors_carry_a_readable_message` |
| `pipeline.ApplicationNotFound.__init__` _1 | message → `None` | `test_errors_carry_a_readable_message` |
| `pipeline.InvalidTransition.__init__` _1 | message → `None` | `test_errors_carry_a_readable_message` |
| `ranking._validate` _2 | `InvalidSkill(skill)` → `InvalidSkill(None)` | `test_invalid_skill_keeps_the_offending_skill` |
| `ranking._validate` _20 | `InvalidSkill(skill)` → `InvalidSkill(None)` | `test_invalid_skill_keeps_the_offending_skill` |
| `pipeline.ApplicationStore.create` _2 | `application_id` → `None` | `test_in_memory_store_ids_lookups_and_listing` |
| `pipeline.ApplicationStore.list_for_posting` _1 | `==` → `!=` | `test_in_memory_store_ids_lookups_and_listing` |
| `ranking.rank_applicants` _37 (earlier unsaved run) | `applied_at or datetime.min` → `and` | `test_ties_use_applied_at_even_when_the_later_applicant_has_the_smaller_id`: a real test gap, the old tie test used ids that sort like the times |

**Traceability matrix** (full matrix for all stories: `traceability/traceability.csv`).

| Evidence | Story | AC | Acceptance test (M1) | API test | End-to-end commit |
| --- | --- | --- | --- | --- | --- |
| E-5, E-6, E-7 | S-1 | AC-1 | `tests/test_s1_pipeline.py::test_ac1_applied_to_screened_listed_under_screened` | `tests/api/test_s1_api.py::test_ac1_move_applied_to_screened_lists_it_under_screened` | [TEAM: `9fb8df2` (page)?] |
| E-5, E-6, E-7 | S-1 | AC-2 | `…::test_ac2_skip_applied_to_interview_refused` | `…::test_ac2_skip_applied_to_interview_refused_and_still_applied` | [TEAM] |
| E-5, E-6, E-7 | S-1 | AC-3 | `…::test_ac3_interview_to_rejected_listed_under_rejected` | `…::test_ac3_move_interview_to_rejected_lists_it_under_rejected` | [TEAM] |
| E-5, E-6, E-7 | S-1 | AC-4 | `…::test_ac4_rejected_to_screened_refused` | `…::test_ac4_rejected_to_screened_refused_and_still_rejected` | [TEAM] |
| E-11 to E-14 | S-3 | AC-6 | `tests/test_s3_ranking.py::test_ac6_flagged_never_above_qualified` | `tests/api/test_s3_api.py::test_ac6_qualified_a_listed_above_flagged_b` | [TEAM: `5237cdb` (API), `9fb8df2` (page)?] |
| E-11 to E-14 | S-3 | AC-7 | `…::test_ac7_qualified_ordered_by_fit_score` | `…::test_ac7_qualified_ordered_b_c_a_by_fit_score` | [TEAM] |
| E-11 to E-14 | S-3 | AC-8 | `…::test_ac8_flagged_applicant_kept_and_stage_unchanged` | `…::test_ac8_flagged_b_kept_and_stage_still_applied` | [TEAM] |

## 8. Three review catches

[TEAM: pick three from the whole project; one is shown in the talk. Candidates from the ledger:]

| Entry | What the AI produced | What was caught | How | What would have happened otherwise |
| --- | --- | --- | --- | --- |
| 11, 13 (M1) | S-1 endpoints | Unknown ids and same-stage moves answered 500, not the design's 404 and 409 | Edge-case check after task 1 | [TEAM] |
| 75, 76 | Logging plan (`1a282de`) | The agent marked Aditya's approved plan done, but the README update for `LOG_LEVEL` had failed and the setting never reached the Docker containers; the fix (`5bad993`) was pushed without a new plan, which AGENTS.md rule 1 requires | Found by Claude Code after merging entry 75 and reported to Aditya (LEDGER 76) | [TEAM] |
| 85 | test-writer's `tests/api/conftest.py` | It shadowed the root conftest and hid that with a module `__getattr__` | Main-session review of the subagent's tests | [TEAM] |
| 98, 99 | The lock hook (`f868c20`) | It blocked read-only `git -C … log` and `sed -n`; the reviewer reported the block instead of working around it | Reviewer run in a separate session | [TEAM] |
| 102 | S-3.md D2 (after `5237cdb` added D5) | D2 said fit score is the only sort key, contradicting D5 and INV-13 | Reviewer finding 2 | [TEAM] |
| [TEAM] | | | | |
