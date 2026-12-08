# FINAL.md: Internal Jobs Board Portal (CS 690 final milestone)

> Claude Code drafted the factual parts from the repository for Abraham Eapen (LEDGER 105); the
> team's decisions were added by Aditya Pothuri (LEDGER 114) and Abraham Eapen (LEDGER 116).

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
| 4b API tests | `tests/api/` (23 tests), `evidence/final/api-red.txt`, tag `final-tests-locked` on `71c9936` (LEDGER 86) |
| 4c, 4d Plan and build | `docs/plans/backend-plan.md`; prompts in `prompts/`; task commits in the plan's table; reviewer report `evidence/final/reviewer-report-s3.md` |
| 4f Green | `evidence/final/green.txt` |
| 5 Connect the page | `tests/characterization/test_data_module.py`, `evidence/final/characterization-after.txt`, `evidence/final/contract-check.md`, README "Try the story", `evidence/final/screens/` |
| 6 Test strength | `.coveragerc` (`fail_under = 80`) and the CI portal gate; `tests/property/test_stage_moves_property.py`; `setup.cfg` `[mutmut]`, `scripts/mutation.sh`; `evidence/final/coverage-backend.txt`, `coverage-frontend.txt`, `mutation-backend.txt` (and `mutation-backend-run1.txt`) |
| 7 Fresh clone | README "Run it", `requirements.txt` (exact pins), `.env.example`, `Makefile`, `evidence/final/fresh-clone.md`, tag `v1.0` and its GitHub release |
| 8 Ledger | `LEDGER.md` (entries 1 to 123), `prompts/` |
| 10 Report | `docs/final-report.pdf` (source `report/FINAL_REPORT.md`, rendered by `report/render_final_pdf.py`) |
| 11 Slides | `docs/final-slides.pdf` (PR #66, LEDGER 113) |
| 11b Backup demo recording | None: the team did not record a backup video (§9) |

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
  clock), not changed (`evidence/final/fresh-clone.md`, LEDGER 92). Decision: kept as it is and
  listed as a known risk in the report (§10); if it fails again, widen the test's one-second
  tolerance in its own commit.
- Reviewer finding 1 (design docs `S-3.md`, `AG-6.md` and the evidence log edited inside build
  commit `5237cdb`, against the contract-first rule): acknowledged. History is not rewritten; the
  one conflict it caused, S-3 D2 against D5, was fixed in `3a2fdf5` (LEDGER 102).
- Reviewer finding 5 (line numbers in `docs/backend-design.md` have drifted): rejected. The design
  says its line numbers are at commit `fba168c`, and §4 of this file gives the current ones at
  `c187f2d`.

### 3b. Scope

| Story | ACs | Works today | Does not work |
| --- | --- | --- | --- |
| S-1 status pipeline | AC-1, AC-2, AC-3, AC-4 | Recruiter moves an application one allowed stage at a time from the portal; refused moves change nothing; data survives a restart (screens `s1-*-after-restart.png`) | No move out of Offer except to Withdrawn: a hire step and a rescinded offer are non-goals until Q-3 is answered (`pipeline.py:44`) |
| S-3 ranked applicants | AC-6, AC-7, AC-8 | Ranked list by fit score with "Does not meet minimum" flags, unscored last, Rejected and Withdrawn left out; data survives a restart (screens `s3-*.png`) | No LLM key is configured, so skill extraction and explanations use their rule-based fallback; an application still being scored is listed last with no score until Gauge finishes |

Extra stories built (each with acceptance tests and ledger entries): S-2, S-4 to S-19, plus the
portal (`docs/design/portal.md`) and the sign-in limit (`docs/design/login-limit.md`). What each
does not do is in its design doc's non-goals and open questions; the system-wide limits are in the
report's risk table (§10).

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
restated after the build (`docs/plans/backend-plan.md`, first paragraph). This happened because
the backend for all the stories was built in the final phase before this milestone's handout set
the order; the handout lets a team that already has a backend do every step it does not yet meet,
so the API tests were written and locked afterwards and their red runs use the older commits.

**API-test review changes** (at least two, with SHAs):

| # | Change | Why | Commit |
| --- | --- | --- | --- |
| 1 | Removed the module `__getattr__` the test-writer added to `tests/api/conftest.py` to hide that it shadowed the root `conftest.py` (both named `conftest`, no `__init__.py`), which broke `from conftest import ...` in about 30 other test files | A workaround hidden in a locked folder would have been locked with it (LEDGER 85) | `a8d385e` |
| 2 | Removed the plugin lookup by path that the same workaround used, and added `tests/api/__init__.py` so the two conftest files no longer clash | Fixes the cause instead of hiding it; the rest of the suite imports the root conftest again (LEDGER 85) | `a8d385e` |

Both changes came from one review of the subagent's tests in the main session, before the tests
were committed, so they share a commit. The same review recomputed AC-6 (`[A, B]`, B flagged,
missing `["kdb+"]`) and AC-7 (`B, C, A`) from the backlog; both matched.

**Plan change** (`docs/plans/backend-plan.md`, "Changes to this plan"): plan v2 left Q-6 open,
so the ranked list had no rule for equal fit scores. Aditya Pothuri decided on 2026-11-16 (A-18,
S-3 D5) that equal scores are ordered by `applied_at`, earliest first, then by `application_id`.
Why: without it the order of equal scores, and so the top five, could change between two views
of the same data (A-18; plan v2 lists Q-6 as "needed for a deterministic top 5"). It became INV-13 and is built in
`5237cdb` (`ranking.py:85-88`).

## 6. Characterization (5a, 5b) and contract check (5c)

**5a findings** (`tests/characterization/test_data_module.py`, 31 tests, `085954b`; recorded, not
fixed; LEDGER 81). Decided by the team on 2026-12-08: three are bugs, not fixed before `v1.0` and
listed as known risks in the report (§10); one is intended.

| # | Finding | Decision |
| --- | --- | --- |
| 1 | `save()` writes any stage without the transition rule (INV-3 holds only because every caller goes through `move_stage`, ADR 0002) | Bug. Known risk; the fix would be a transition check in the store as well |
| 2 | `api.pipeline` trusts its caller for the role (the route's dependency does the check) | Bug. Known risk; the fix would be a role check inside `api.pipeline` as well as the route's |
| 3 | The in-memory store accepts blank ids | Bug. Known risk; the fix would be to refuse a blank id in the in-memory store |
| 4 | In process, ranked entries mix tuple and list for `missing_required` | Intended: both serialize to the same JSON list, which is what the contract (E7) specifies |

**5b swap.** None was needed: the portal already called the API's endpoint functions in process
(`docs/plans/backend-plan.md` "How the page calls the API"), so the data module's functions and
names did not change. The characterization tests re-run at `c559593` with the backend running
gave the same result (`evidence/final/characterization-after.txt`, LEDGER 88). No intended
changes to list.

**5c contract check.** 11 findings (`evidence/final/contract-check.md`: the `contract-checker`
subagent's report, run 2026-11-28 at `8a7f18d`, LEDGER 87). Each was checked again against the code
at `9050e22` and decided by Abraham Eapen on 2026-12-05 (LEDGER 100, 101;
`docs/final/contract-check-answers.md`). Every fix is on the contract side: the code already did
what the contract now says, so the contract changed alone, first (handout 4e).

| # | Endpoint | Finding (short) | Answer | Where |
| --- | --- | --- | --- | --- |
| 1 | E1–E7 | `docs/openapi.json` lists no 401, 403, 404, 409 or 429 responses, though §3.3 said the fields were listed there | **Fixed** (contract): §3.3 now says the §3.2 and §3.4 tables are the contract and openapi.json is FastAPI's generated description, listing only its own 422 | `892f10f` |
| 2 | E1–E7 | openapi.json success bodies are untyped objects (no response models) | **Fixed** (contract): same §3.3 change; success fields are specified only in the tables, which `tests/api/` checks | `892f10f` |
| 3 | E4 | openapi.json shows no request body for apply | **Rejected**: deliberate; `apply_body` (`api.py:430`) reads the raw body so that no body at all is accepted (S-7 §4, S-17 §4), and §3.3 says so; behaviour matches E4 | — |
| 4 | E2 | The optional `hiring_manager_email` (S-11) and its 422 are not in E2 | **Fixed** (contract): E2's request body and 422 now list it | `892f10f` |
| 5 | E4 | E4's error bodies carry `posting_id`, not listed in the row | **Fixed** (contract): `posting_id` listed on 404, 422 `notice_not_acknowledged`, 409 `already_applied` and 409 `posting_closed` | `892f10f` |
| 6 | E4 | The code checks 404, then 422 notice, then 409s; the general order puts 422 before 404 | **Fixed** (contract): E4 gives its own order (S-7 R7, S-17 §4), and the general line says its 422 is request-model validation only | `892f10f` |
| 7 | E6 | The pipeline leaves out applications being erased; INV-5 says every application is in one list | **Fixed** (contract): E6 says erased applications are left out (S-9 D6), and INV-5 is qualified to match | `892f10f` |
| 8 | E3 | `controller`'s keys are not spelled out | **Fixed** (contract): E3 lists `{"legal_entity", "office_name", "contact_email"}` | `892f10f` |
| 9 | E5 (page) | For an unknown id with a bad stage, the page answers 404 where the API answers 422 | **Rejected**: the page's order (session, CSRF, role, existence 404, then the action's checks) is decided in `portal.md` §4.7 [20] and cited at `web/routes.py:4-5`; the JSON API keeps §3.2's order | — |
| 10 | E3, E6, E7 | openapi.json lists a 422 for GET routes, which cannot happen | **Rejected**: FastAPI adds a default 422 to every route; §3.3 now says openapi.json is not the source of error codes | — |
| 11 | E1 (page) | The page does not count an empty email or password toward the lockout; the API counts an empty email | **Rejected**: designed and written down in `login-limit.md` (lines 22 and 28 for the page, line 52 for the API); status and error code match E1 either way | — |

Totals: 7 fixed (one commit, `892f10f`), 4 rejected with a reason. The checker said it was unsure
about 9 and 11; both follow decisions already in the design docs.

## 7. Mutation score (6c) and traceability (6d)

**Mutation score:** 107 killed / 107 tested = **100%** at `98c8013`
(`evidence/final/mutation-backend.txt`). The first run at `085954b` scored 99 / 107 = 92.5%
(`evidence/final/mutation-backend-run1.txt`). Scope: `pipeline.py` and `ranking.py` only
(`setup.cfg`), not the API routes or the stores. The survivor set changed by one mutant between
identical runs, so the score is not fully repeatable (LEDGER 82).

What it says: the tests for the two story modules notice almost every small change to their logic.
Most survivors of the first run were error messages replaced by `None`, which no test read; one
(`applied_at or` → `and`) was a real gap in the tie-break test. It says nothing about the API routes,
the stores or the agents, which were not mutated.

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

**Traceability matrix** (full matrix for all stories: `traceability/traceability.csv`). The
end-to-end commit is the one that connected the page to the API, `9fb8df2` (plan task 9); the API
under it came in `4839332` and `18dbaf4` (S-1) and `5237cdb` (S-3). For AC-2 and AC-4 the page
offers only allowed moves, so the refusal itself is shown through the API.

| Evidence | Story | AC | Acceptance test (M1) | API test | End-to-end commit |
| --- | --- | --- | --- | --- | --- |
| E-5, E-6, E-7 | S-1 | AC-1 | `tests/test_s1_pipeline.py::test_ac1_applied_to_screened_listed_under_screened` | `tests/api/test_s1_api.py::test_ac1_move_applied_to_screened_lists_it_under_screened` | `9fb8df2` |
| E-5, E-6, E-7 | S-1 | AC-2 | `…::test_ac2_skip_applied_to_interview_refused` | `…::test_ac2_skip_applied_to_interview_refused_and_still_applied` | `9fb8df2` |
| E-5, E-6, E-7 | S-1 | AC-3 | `…::test_ac3_interview_to_rejected_listed_under_rejected` | `…::test_ac3_move_interview_to_rejected_lists_it_under_rejected` | `9fb8df2` |
| E-5, E-6, E-7 | S-1 | AC-4 | `…::test_ac4_rejected_to_screened_refused` | `…::test_ac4_rejected_to_screened_refused_and_still_rejected` | `9fb8df2` |
| E-11 to E-14 | S-3 | AC-6 | `tests/test_s3_ranking.py::test_ac6_flagged_never_above_qualified` | `tests/api/test_s3_api.py::test_ac6_qualified_a_listed_above_flagged_b` | `9fb8df2` |
| E-11 to E-14 | S-3 | AC-7 | `…::test_ac7_qualified_ordered_by_fit_score` | `…::test_ac7_qualified_ordered_b_c_a_by_fit_score` | `9fb8df2` |
| E-11 to E-14 | S-3 | AC-8 | `…::test_ac8_flagged_applicant_kept_and_stage_unchanged` | `…::test_ac8_flagged_b_kept_and_stage_still_applied` | `9fb8df2` |

## 8. Three review catches

Chosen by the team on 2026-12-08; the first is shown in the talk.

| Entry | What the AI produced | What was caught | How | What would have happened otherwise |
| --- | --- | --- | --- | --- |
| 85 | The `test-writer` subagent's `tests/api/conftest.py` | It shadowed the root `conftest.py` and hid that with a module `__getattr__` and a plugin lookup by path | Main-session review of the subagent's tests before commit | The workaround would have been locked with `tests/api/` under `final-tests-locked`, where no agent may edit it, and about 30 test files would have depended on a hidden import trick |
| 102 | `docs/design/S-3.md` D2, left as "fit score is the only sort key" when `5237cdb` added D5 | D2 contradicted D5 and INV-13, which the code follows | `reviewer` subagent finding 2 (`evidence/final/reviewer-report-s3.md`), fixed by Abraham Eapen in `3a2fdf5` | Anyone working from the design doc, a person or an agent, could have "fixed" `ranking.py` to drop the tie-break, and the ranked order would change between views |
| 11, 13 (M1) | The S-1 stage endpoints | Unknown ids and same-stage moves answered 500, not the design's 404 and 409 | By-hand edge-case checks of the endpoint (LEDGER 11); fixed in `fe749ff` (409) and `6889508` (404) | A typo in an id or a double click would have shown a server error, and a client could not tell a bad request from a crash |

Other candidates considered: LEDGER 75 and 76 (the logging plan marked done although `LOG_LEVEL`
never reached the containers; found by Claude Code itself), and LEDGER 98 and 99 (the lock hook
blocked read-only commands; the reviewer reported it instead of working around it).

## 9. Backup demo recording

The team did not record a backup video of the demo (handout 11b). If the live demo fails, the
screenshots in `evidence/final/screens/` show each outcome after a restart.
