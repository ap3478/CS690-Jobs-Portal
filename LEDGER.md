# Provenance ledger

Same format as the assignments. One entry per reviewable change, written when the change is finished.

```text
## Entry <n>
artifact:  what this entry covers: a file, a commit SHA, or a document
tool:      product name, model name and version, and the date of use
prompts:   one-line summary of each prompt; the full prompt is saved
           in prompts/ and referenced here by path
review:    what you read, what you changed, what you rejected, and why
checks:    the commands you ran and their results
evidence:  the story, acceptance criterion, or evidence ID this traces to
risk:      what is still unverified after this change
```

---

## Entry 1
artifact:  docs/interviews/ (questions.md, INT-01..INT-05.md, participation.md,
           compliments_predictions.md, lesson.md); commit d984dd1
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-09
prompts:   kick-off: generate Milestone 1 deliverables from the team's interview notes;
           prompts/session_kickoff_prompt.md
review:    The agent transcribed the team's four .docx interview files into five numbered
           note files and added P-numbers. It did not reword any answer. Two files had both
           been labeled INT-01, so the agent proposed renumbering them INT-01 to INT-05.
           Abraham confirmed that all five are real interviews and approved the numbering. The
           agent moved INT-03's compliment and prediction to the CP list, marked the two
           unanswered INT-04 questions "No answer recorded", and wrote no answers of its own.
checks:    grep -c "^P[0-9][0-9]:" docs/interviews/INT-0*.md → INT-01 9, INT-02 6, INT-03 10,
           INT-04 15, INT-05 15; manual diff of each answer against its source .docx text
evidence:  INT-01..INT-05; Deliverable 2
risk:      Dates and team members for INT-01, INT-02, INT-04 and INT-05 are not yet recorded
           in participation.md. Consent wording is recorded only for INT-03, so consent for
           the other four is unverified in writing.

## Entry 2
artifact:  evidence/evidence_log.md (24 E, 7 A, 9 Q); commit d984dd1
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-09
prompts:   build the evidence log with the Assignment 3 scheme; prompts/session_kickoff_prompt.md
review:    The agent drafted every entry and cited an interview paragraph for each E entry. It
           logged the INT-04:P10 vs INT-05:P08 disagreement as Q-2 rather than picking a side,
           and made the proposal's own rules (stage names, forward-only moves, Rejected final,
           no SSO, English documents) A entries. Owners follow proposal roles. Abraham reviewed
           the draft and chose "Proceed as drafted"; there were no edits.
checks:    grep -c "^| E-" → 24; "^| A-" → 7; "^| Q-" → 9; grep for "CP-" or "SYN" in
           the log → 0 hits
evidence:  E-1..E-24, A-1..A-7, Q-1..Q-9
risk:      E-13 and E-19 rest on one hiring manager's general statements (Stated), not on
           observed events. Owner assignments by role have not been confirmed by Ketan and Aditya.

## Entry 3
artifact:  backlog/backlog.md (S-1..S-13, INVEST, AC-1..AC-19, ranking and cut line); commit d984dd1
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-09
prompts:   write the Deliverable 4 backlog; prompts/session_kickoff_prompt.md
review:    The agent wrote 13 stories. S-12 is marked Assumption (A-7) with a clarifying
           question; all others cite E entries. Values not settled by interviews use named
           settings (APPLICANT_STAGE_LABELS, ERASURE_MAX_MINUTES, EXPLANATION_MAX_WORDS) rather
           than numbers. The agent checked that no AC settles a Q entry: AC-2 and AC-4 rest on
           the explicit A-2 and A-3, and no AC moves out of Offer (Q-3). Abraham chose "Proceed
           as drafted".
checks:    every S row has an E or A trace (13/13); every AC row has one Given, one When,
           one Then (19/19); grep for the numbers "5 minutes" or "15" in the AC table → 0
evidence:  S-1..S-13; AC-1..AC-19
risk:      The ranking above the cut line has not been reviewed by Aditya (Project Lead, who
           owns scope decisions). A-1 (stage names) has not been confirmed with any recruiter.

## Entry 4
artifact:  docs/design/S-1.md and docs/design/S-3.md, first drafts; commit 7583dd4
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-09
prompts:   write the 9-section design docs for S-1 (build) and S-3 (design only);
           prompts/session_kickoff_prompt.md
review:    Abraham chose the stories: build the status pipeline, design the ranking. S-3
           carries the invariant "no flagged applicant above a qualified one". Each doc has
           at least 2 non-goals, 3 checkable rules, 3 edge cases, 3 decisions, and open
           questions that each end with "Do not build anything that depends on this. Stop and ask."
checks:    grep -c "Stop and ask" → S-1: 3, S-3: 3 (before the gap check)
evidence:  S-1 (E-5, E-6, E-7), S-3 (E-11..E-14); AC-1..AC-4, AC-6..AC-8
risk:      Both docs are over one page (each under two). R5 in S-1 is checked only
           indirectly by the AC tests.

## Entry 5
artifact:  docs/design/S-1-gap-check-reply.md, S-1-gap-adjudication.md, and section 8 of S-1.md;
           commit 17ac5ac
tool:      Claude Code subagent, Claude Opus 5.5 (claude-opus-5-5), 2026-11-09
prompts:   lecture gap-finding prompt; prompts/gap_check_prompt.md
review:    A fresh subagent that saw only S-1.md returned 28 questions, saved verbatim. 4
           were already answered (§4, evidence log); 24 were real gaps. 22 were decided as
           D6–D11, #23 became a non-goal (no move history), and #7 (duplicate applications)
           became open question OQ-4 rather than being guessed. D6 makes Offer → {} explicit
           so no test depends on moves out of Offer.
checks:    count of rows in the adjudication table = 28; every "Real gap" row names a D, OQ,
           §3 or §9 change that exists in S-1.md (checked by hand)
evidence:  S-1; Q-1, Q-3, Q-4
risk:      D9 relies on FastAPI's default 422 body, which no test pins. A FastAPI upgrade
           could change it without any test noticing.

## Entry 6
artifact:  docs/design/S-3-gap-check-reply.md, S-3-gap-adjudication.md, and section 8 of S-3.md;
           commit 17ac5ac
tool:      Claude Code subagent, Claude Opus 5.5 (claude-opus-5-5), 2026-11-09
prompts:   lecture gap-finding prompt; prompts/gap_check_prompt.md
review:    A fresh subagent that saw only S-3.md returned 30 questions, saved verbatim. 5
           were already answered; 25 were real gaps. Normalization (strip/casefold), the
           exception hierarchy and validation order were decided as D1, D5 and D6. The HTTP
           endpoint was deferred to S-4 (D7). Questions 19 and 20 (applications with no score,
           Rejected applicants) became OQ-4. Tie order stays OQ-1; it was not decided.
checks:    count of rows in the adjudication table = 30; grep -c "Stop and ask" S-3.md → 4
evidence:  S-3; Q-5, Q-6, Q-9
risk:      D1's case-insensitive sort of missing_required and the InvalidSkill exception
           have no AC; they will be unverified until S-3 is built.

## Entry 7
artifact:  README.md, AGENTS.md, requirements.txt, pytest.ini, .gitignore; commits d984dd1
           and 17ac5ac
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-09
prompts:   set up the Deliverable 6a repository files; prompts/session_kickoff_prompt.md
review:    AGENTS.md states the stack, the test command, the folders the agent must not
           change (tests/, docs/, backlog/, evidence/, LEDGER.md, prompts/), and "show a plan
           and wait". Dependencies are pinned to exact versions. Abraham chose the stack
           (Python + FastAPI + pytest).
checks:    python3 -m venv .venv && pip install -r requirements.txt → ok;
           python -m pytest -q runs from the repo root
evidence:  Deliverable 6a
risk:      The fresh-clone install has not yet been run on a second machine or on Windows.

## Entry 8
artifact:  tests/test_s1_pipeline.py (AC-1..AC-4), tests/test_s3_ranking.py (AC-6..AC-8);
           commit 17ac5ac
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-09
prompts:   write the tests from the acceptance criteria before any code exists;
           prompts/session_kickoff_prompt.md
review:    Each test name holds its AC ID, and each test has a comment quoting its
           Given/When/Then. Expected values come from the ACs (stage names, 409 body). S-3
           tests are skipped with reason "AC-n: S-3 not built in Milestone 1". The tests
           imported nothing from src at write time.
checks:    python -m pytest -q → 4 errors (ModuleNotFoundError: jobsboard.api), 3 skipped,
           as expected before the build
evidence:  AC-1..AC-4, AC-6..AC-8
risk:      AC-3 sets up Interview by calling the move endpoint under test, so a bug in
           forward moves would fail AC-3's setup rather than its assertion.

## Entry 9
artifact:  docs/plans/S-1-plan.md; prompts/s1_task_AC-1.md, prompts/s1_task_AC-2.md,
           prompts/s1_task_AC-3.md, prompts/s1_task_AC-4.md; commit 537d708
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-09
prompts:   write the plan before editing; prompts/s1_plan_prompt.md
review:    The plan has a How section (2 new files, an in-memory dict store) and 4 tasks, one
           per AC. Abraham approved the plan and the striking of 3 steps that were not asked
           for: a GET /applications/{id} endpoint, a moved_at timestamp (a §3 non-goal), and
           Offer → Rejected (open question OQ-1).
checks:    git diff --stat before the commit: only docs/plans/ and prompts/ changed
evidence:  S-1; AC-1..AC-4
risk:      The plan's estimates are unverified, and task boundaries overlap: Task 1
           creates the full transition table, so AC-3 passes before Task 3.

## Entry 10
artifact:  src/jobsboard/pipeline.py, src/jobsboard/api.py (new); commit bb06aba
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-09
prompts:   bounded task AC-1; prompts/s1_task_AC-1.md
review:    The plan was shown and approved by Abraham before any edit. Only the two named
           files changed. Read the diff: the R1 table matches S-1.md (Offer → {} per D6), the
           Application dataclass is frozen, a move replaces the record, and the pipeline
           returns all five keys.
checks:    python -m pytest -q → 2 passed (AC-1, AC-3), 2 failed (AC-2, AC-4: unhandled
           InvalidTransition → 500), 3 skipped. By-hand edge cases: lowercase "screened" → 422;
           "Hired" → 422; whitespace applicant_id → 422; empty posting → 5 empty lists;
           same-stage move → 500; unknown application → 500 (to be fixed in Tasks 2 and 4)
evidence:  AC-1; S-1 R1, R3, R5, D4, D6, D10
risk:      Unknown application IDs still return 500 instead of 404 until Task 4.

## Entry 11
artifact:  src/jobsboard/api.py (409 handler); commit fe749ff
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-09
prompts:   bounded task AC-2; prompts/s1_task_AC-2.md
review:    The plan (one exception handler, api.py only) was shown and approved by Abraham
           before the edit. Read the diff: 16 lines added, 2 changed, all in api.py. The body
           uses the stage .value strings, as the AC requires. Nothing else changed.
checks:    python -m pytest -q → 4 passed, 3 skipped (AC-4 also passes now, because it was
           blocked only by the 409 mapping). By-hand edge cases: same-stage move → 409 (was
           500); lowercase and unknown stage names → 422; unknown application → still 500
evidence:  AC-2 (and AC-4); S-1 R2, R4, D5
risk:      An unknown application_id still returns 500, not the 404 in S-1.md §4. No AC
           covers 404, so only the Task 4 by-hand check guards it.

## Entry 12
artifact:  verification of AC-3 against src/jobsboard/pipeline.py (no code change); verified at commit f16623c
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-09
prompts:   bounded task AC-3; prompts/s1_task_AC-3.md
review:    Abraham approved the plan as verify-only, because Task 1 had already created the
           full R1 table. Read pipeline.py line 46: Interview → {Offer, Rejected}, matching
           S-1.md R1. No file was edited.
checks:    python -m pytest -q tests/test_s1_pipeline.py::test_ac3_interview_to_rejected_listed_under_rejected
           → 1 passed; git status → clean
evidence:  AC-3; S-1 R1, R3
risk:      Because Task 1 created the table in one step, the AC-3 test never failed before it
           passed. Its ability to catch a missing Interview → Rejected entry has not been
           shown by a failing run.

## Entry 13
artifact:  src/jobsboard/api.py (404 handler); commit 6889508
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-09
prompts:   bounded task AC-4; prompts/s1_task_AC-4.md
review:    The plan (a 404 handler in api.py only) was shown and approved by Abraham before
           the edit. Read the diff: 17 lines added in api.py only. The 404 body matches
           S-1.md §4, and the imports were regrouped.
checks:    python -m pytest -q → 4 passed, 3 skipped. By-hand edge cases: unknown id → 404
           {"error": "application_not_found", "application_id": "nope"}; Interview → Screened
           → 409; Offer → Rejected → 409 (D6; OQ-1 still open); missing body → 422
evidence:  AC-4; S-1 R2, R4, D3, D6
risk:      The 404 path and R5 (each application in exactly one stage list) have no
           automated test; they were checked only by hand in this session.

## Entry 14
artifact:  traceability/traceability.csv, report/build_report.py, report/render_pdf.py,
           report/REPORT.md, report/CS690_M1_Report.pdf, report/test_output_6e.txt; commit b00efca
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-09
prompts:   build the Deliverable 7 matrix and the submission PDF with a table of contents;
           prompts/session_kickoff_prompt.md
review:    The matrix has one row per AC (19 rows): 7 name tests that exist in the repo, 12
           say "Not yet written". The report is generated from the repository files, so the
           PDF and the repo cannot drift apart. Rendered pages 16, 22 and 23 were checked
           visually. Two formatting bugs were found and fixed: lists after bold labels ran
           into paragraphs, and inline code broke mid-word. Only blank lines were added to the
           docs; no wording changed.
checks:    for each test name in the CSV: grep "def <name>" tests/*.py → 7/7 found.
           Fresh clone + pip install + python -m pytest -q → 4 passed, 3 skipped (saved
           to report/test_output_6e.txt). The PDF is 34 pages; its TOC shows page numbers.
evidence:  AC-1..AC-19; Deliverables 6e and 7
risk:      The repository URL in the report is still a TODO. The fresh-clone check ran
           against a local clone, not a clone from GitHub.

## Entry 15
artifact:  contribution/Abraham_Eapen_contribution.md (+ PDF), docs/interviews/participation.md
           (Abraham on INT-04 and INT-05); commit recorded in git log after entry 14
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-09
prompts:   draft the Deliverable 9 statement from Abraham's answers; prompts/session_kickoff_prompt.md
review:    Abraham said he took part in INT-04 and INT-05 and that his personal authorship is
           the notes for those interviews. The agent removed two sentences from its own first
           draft because they claimed reviews Abraham had not described (checking teammates'
           transcriptions, and finding the 500 errors himself). The teammate-review part is
           left as a TODO for Abraham to write.
checks:    grep "TODO" contribution/Abraham_Eapen_contribution.md → 1 (teammate review);
           the signature and date lines are blank for a hand signature
evidence:  Deliverable 9; INT-04, INT-05
risk:      Dates, formats and team members for INT-01 to INT-03 and the dates for INT-04 and
           INT-05 are still unfilled, so the requirement that every member took part in at
           least one interview is not yet shown.

## Entry 16
artifact:  SHA roll-up of AI-assisted commits not named in an earlier entry: c53a9a5, f16623c,
           18a5bae (ledger commits), 1146cb9 (contribution statement draft, participation, entries 14–15),
           a01db91 (rebuilt report PDF and contribution PDF)
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-09
prompts:   no new prompt; covered by prompts/session_kickoff_prompt.md
review:    Compared git log --oneline against every artifact line in entries 1–15. All 13
           commits now appear in at least one entry. The commit that adds this entry is
           ledger-only.
checks:    git log --oneline | wc -l → 13 before this entry; python -m pytest -q → 4 passed, 3 skipped
evidence:  Deliverable 8
risk:      The report PDF names a01db91's parent as its build commit. If any file changes
           before submission, the PDF must be rebuilt (python report/build_report.py, then
           render_pdf.py), or the PDF and the repo will disagree.

## Entry 17
artifact:  review fixes 1–5: docs/design/S-1.md, S-3.md, both gap adjudications,
           evidence/evidence_log.md (Q-4), backlog/backlog.md (S-14, AC-20, ranking),
           docs/proposal_followup.md (new), traceability.csv (AC-20), README.md, code comments
           in src/jobsboard/; commit 4c3b6e5
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-09
prompts:   Abraham: "fix items 1 to 5. prompt me if any for reviews, decision making, and
           validation" (following the agent's audit of the repo against the handout and
           proposal); recorded in prompts/review_fixes_prompt.md
review:    Abraham decided three points: S-14 for scans goes below the line; S-12 stays below
           with the change recorded; moves out of Offer become an S-1 non-goal instead of D6.
           These edits to team-owned docs/design/, backlog/ and evidence/ were made at
           Abraham's explicit request.
           (1) Both design docs were cut to fit 2 pages, and rules stated twice were removed
           (old S-1 D2, D3, D5 repeated R1 and R2; old S-3 D2, D3 repeated R2, R5, R6).
           (2) Q-4 now asks only who sets Withdrawn and whether it can be reopened, so AC-16
           no longer answers it. (3) S-1 D6 was removed; Offer → {} stays in R1 and is
           listed as a non-goal.
           Errors caught during the trim: a merged edge-case bullet said that same-stage and
           backward moves return 422 (they return 409); restored. Several gap-check decisions
           had been cut too far (IDs stored as given, HTTP-only validation, FastAPI path
           defaults, stack, test isolation); restored. Both adjudication tables were rewritten
           to point at the new section numbers.
checks:    Page count at Letter, 11pt DejaVu Sans, 1-inch margins, normal heading sizes:
           S-1 2 pages (643 words), S-3 2 pages (667 words). With a browser's default heading
           spacing both still run to 3 pages. grep "Stop and ask": S-1 4, S-3 4.
           python -m pytest -q → 4 passed, 3 skipped. The traceability CSV has 20 rows.
evidence:  S-1, S-3, S-8, S-10, S-12, S-14; AC-16, AC-20; Q-3, Q-4; E-19
risk:      The "two pages" limit depends on the font and heading sizes; a grader viewing the
           markdown on GitHub may see more than two screens. S-14's AC-20 assumes OCR can read
           "kdb+" from a PNG; no sample scan has been tried. The design docs were trimmed
           after the gap check and were not re-run through it.

## Entry 18
artifact:  docs/interviews/participation.md (INT-04, INT-05 rows), INT-04.md and INT-05.md
           headers; commit f147734
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-09
prompts:   Abraham: "Prompt me to fill out questions in the participation table related to
           Abraham Eapen"; prompts/participation_prompt.md
review:    Every value came from Abraham's answers to the agent's questions; the agent wrote no
           new facts. Abraham first said a teammate attended at one or both interviews, then
           answered "Abraham only" for each when asked per interview. The per-interview answers
           were used.
checks:    grep "\[fill in\]" docs/interviews/participation.md → INT-01, INT-02, INT-03 only
evidence:  Deliverable 2b; INT-04, INT-05
risk:      Dates are recorded only to the week (2026-11-02). Consent for INT-04 and INT-05 is
           Abraham's recollection, not a contemporaneous written note. Ketan and Aditya do not
           appear in any row yet, so "every member takes part" is still unshown.

## Entry 19
artifact:  SHA roll-up of AI-assisted commits not named in an earlier entry: 704f4d7 (ledger
           entry 16), 720b0e3 (ledger entry 17 + prompts/review_fixes_prompt.md), 560eed3
           (report PDF rebuilt after the review fixes), 84f3110 (ledger entry 18 +
           prompts/participation_prompt.md), 537b943 (report PDF rebuilt after the
           participation update). Also fixes entry 9: its prompt path is now the four real
           files, and its risk line no longer starts with the word "None".
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-09
prompts:   Abraham: "Fix ledger problems now"; prompts/ledger_fix_prompt.md
review:    Checked every prompts/ path in this ledger against the files on disk, and every
           commit in git log against the ledger text. Entry 9's wording was changed, but
           what it records was not.
checks:    for each prompts/*.md path in LEDGER.md: test -f → all present; for each SHA in
           git log --format=%h: grep -q in LEDGER.md → all present except the commit that
           adds this entry
evidence:  Deliverable 8
risk:      The commit that adds this entry, and any later commit, is not named here. Each
           future AI-assisted commit needs its own entry or a later roll-up.

## Entry 20
artifact:  Public-repository preparation: redacted docs/interviews/INT-02..INT-05.md,
           participation.md, compliments_predictions.md, evidence_log.md (E-11, E-12, E-24,
           Q-9), S-3.md OQ-3 example, backlog AC-9 and AC-20 examples, README and report
           (UCIDs removed), contribution statement, and prompts/session_kickoff_prompt.md.
           Git history rewritten with git filter-branch: every commit's author and committer
           is now AbrahamEapen@users.noreply.github.com, older versions get the same
           redactions, and report/CS690_M1_Report.pdf, report/REPORT.md and
           contribution/Abraham_Eapen_contribution.pdf were removed from older commits (they
           held unredacted text) and regenerated at the tip. Old → new SHAs (all SHAs in
           this ledger now use the new values):
           3a5a873 -> d984dd1
           a5d472e -> 7583dd4
           6277a0b -> 17ac5ac
           5b39391 -> 537d708
           38cc342 -> bb06aba
           12dc16d -> c53a9a5
           3dd5592 -> fe749ff
           09b7f77 -> f16623c
           2848930 -> 6889508
           52bfc46 -> 18a5bae
           6ed52f2 -> b00efca
           62d56e9 -> 1146cb9
           d202a40 -> a01db91
           27510a4 -> 704f4d7
           0c92988 -> 4c3b6e5
           36293a0 -> 720b0e3
           c1092c7 -> 560eed3
           0cb68a4 -> f147734
           c242d20 -> 84f3110
           9b2d524 -> 537b943
           be6b81d -> d09675d
           3642b6b -> 19df87d
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-09
prompts:   Abraham asked about data sensitivity, then said "the repo is public for now so
           please update accordinly"; prompts/public_repo_prompt.md
review:    Identifying or confidential details were generalized and marked in [brackets],
           so readers can see where the raw notes were edited. Details covered: employer
           type and team, job title, exact months, a third party's eligibility outcome, a
           remark about an identifiable colleague, INT-05's teams and tenure, and INT-02's
           dollar amounts and hiring metrics. Every E entry still says what its cited paragraph says. Q-9 and
           S-3 OQ-3 now use a neutral synonym example. AC-9 and AC-20 (no tests yet) now use
           neutral skills. AC-6 and AC-8 keep "kdb+" because their tests exist and tests/ is
           protected; it is a generic skill name with no link to the generalized INT-03 notes.
           Four commits are now empty: the three PDF-rebuild commits (560eed3, 537b943,
           a01db91) and the redaction commit 19df87d, whose changes were applied back through
           history. They are kept so the SHA map stays one-to-one.
checks:    git grep over every commit (git rev-list --all) for the generalized terms and
           the UCIDs → no hits outside this entry;
           git log --format=%ae | sort -u → the no-reply address only; python -m pytest -q → 4 passed, 3 skipped.
           A backup bundle of the pre-rewrite history is kept outside the repo, in the
           agent's scratchpad.
evidence:  Handout "Interviewing people": no names or identifying details in notes or evidence
risk:      Generalized details could still identify someone to a colleague who knows the
           context. INT-03's consent promised use "only for our report", so a public repo
           may go beyond it; this was not re-confirmed with the interviewee. Before any
           future push, check that the commit emails are still the no-reply address.

## Entry 21
artifact:  docs/interviews/participation.md (INT-01..INT-03 rows; the TODO note replaced by a
           per-member summary), INT-01.md, INT-02.md and INT-03.md headers; commit e28dc0f.
           This entry also names the ledger commit for entry 20, 2950088.
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-09
prompts:   Abraham: "I have the dates for Ketan and Aditya. please prompt me";
           prompts/participation_teammates_prompt.md
review:    Every value came from Abraham's answers on his teammates' behalf. INT-03's date
           and format were already in its original notes; only the team member was added.
           Each member now appears in at least one row: Aditya (INT-01, INT-02), Ketan
           (INT-03), Abraham (INT-04, INT-05).
checks:    grep -c "\[fill in\]" docs/interviews/participation.md → 0; git log -1 --format=%ae
           → the no-reply address
evidence:  Deliverable 2b; INT-01..INT-03
risk:      The INT-01..INT-03 details and consent were reported by Abraham, not confirmed
           by Ketan or Aditya in writing. INT-01, INT-02, INT-04 and INT-05 dates are
           recorded only to the week.

## Entry 22
artifact:  contribution/Abraham_Eapen_contribution.md and .pdf, completed and signed; commit
           371d0d9. This entry also names the ledger commit for entry 21, 0c4a544.
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-09
prompts:   Abraham: "prompt me for my contribution statement, signature , and date";
           prompts/contribution_prompt.md
review:    The teammate review, the findings, the E-entry check, the signature form and the
           date all come from Abraham's answers. The AI-assisted table was updated to cover
           entries 16–21 and the current backlog (S-1..S-14, AC-1..AC-20). The agent
           corrected its own draft twice before committing. It had miscounted Abraham's E
           entries as 16 and 8; checking the log with awk gave 15 (INT-04/05) and 9
           (INT-01..03). It had also added "no problems in Ketan's INT-03 notes", which
           Abraham did not say; that line was removed.
checks:    awk over evidence_log.md sources → INT-04/05 only: E-1..E-4, E-8..E-10, E-13,
           E-14, E-16..E-20, E-24 (15); citing INT-01..03: E-5..E-7, E-11, E-12, E-15,
           E-21..E-23 (9). grep TODO contribution/Abraham_Eapen_contribution.md → 0
evidence:  Deliverable 9; AI policy (a person checks every claim before it enters the log)
risk:      The 9 E entries from INT-01..INT-03 have not been checked against the notes by any
           person; Aditya and Ketan need to do it. The statement says nothing about Ketan's
           INT-03 notes beyond the general review.

## Entry 23
artifact:  report/build_report.py (REPO_URL), report/REPORT.md and CS690_M1_Report.pdf
           rebuilt; commit ea11ad3. This entry also names the ledger commit for entry 22,
           e02c5ea. Push to https://github.com/ap3478/CS690-Project attempted on 2026-11-09:
           HTTPS had no credentials; SSH authenticated as AbrahamEapen but was denied
           (no write access to ap3478's repo). Nothing has been pushed yet.
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-09
prompts:   Abraham: "Push to https://github.com/ap3478/CS690-Project"; prompts/push_prompt.md
review:    Before pushing, the remote was checked with git ls-remote: it exists and is empty,
           so nothing was overwritten. The report's repository line was changed from the
           TODO to the URL, and the PDF was rebuilt. No other content changed.
checks:    git ls-remote → no refs (empty repo); git log --format=%ae | sort -u → the no-reply
           address only; python -m pytest -q → 4 passed, 3 skipped
evidence:  Turn-in instructions (GitHub repository URL)
risk:      The commit that adds this entry is not named here. The repository belongs to
           Aditya's account (ap3478), so collaborator access and its public/private setting
           are his to manage. Clone and test from GitHub itself after the push.

## Entry 24
artifact:  First successful push of branch main to https://github.com/ap3478/CS690-Project
           (29 commits, tip 7fea4c8). This entry also names the ledger commit for entry 23,
           7fea4c8.
           Ledger commit: 12a1419 (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-09
prompts:   Abraham: "I have accepted the invite . please repush to
           https://github.com/ap3478/CS690-Project.git"; prompts/push_prompt.md
review:    Abraham accepted collaborator access to ap3478's repository, and the push went over
           SSH as AbrahamEapen. The remote was empty before the push, so nothing was
           overwritten.
checks:    git push -u origin main → "[new branch] main -> main". A fresh clone from GitHub
           has 29 commits, all authored with the no-reply address. Running pip install -r
           requirements.txt and python -m pytest -q there → 4 passed, 3 skipped (AC-6, AC-7,
           AC-8 skipped with their AC IDs).
evidence:  Turn-in instructions (GitHub repository URL); Deliverable 6e
risk:      The commit that adds this entry is not named here. The repository is public:
           the redacted interview notes are visible to anyone, and INT-03's consent
           ("used only for our report") has not been re-confirmed for public use.

## Entry 25
artifact:  Project moved to https://github.com/ap3478/CS690-Jobs-Portal with full history
           (31 commits, tip bb755b7, same as ap3478/CS690-Project). On branch
           docs/agent-redesign: docs/plans/implementation_plan_v2.md (copied from the team's
           plan), docs/proposal_followup.md (new-scope table), evidence/evidence_log.md
           (A-8 to A-11, Q-10 to Q-15), backlog/backlog.md (S-15 to S-18, AC-21 to AC-34,
           settings, INVEST rows, revised §4e ranking), docs/design/architecture.md,
           docs/design/AG-1.md to AG-9.md, docs/design/S-8.md, docs/design/S-9.md,
           traceability/traceability.csv (rows for AC-21 to AC-34), README.md.
           Commit: 5d245ac (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-15
prompts:   X (project thread): "yes but I want to create a separate repo"; "separate repo for the
           entire project"; the offer to draft the proposal follow-up, backlog stories with ACs,
           and design updates from implementation_plan_v2.md.
review:    Not yet reviewed by a team member. The changes go in as a pull request; under
           AGENTS.md the team owns docs/design/, backlog/ and evidence/, so each member should
           check the parts they own (Abraham: AG-1, AG-2, AG-3, AG-9, S-8, S-9; Aditya: AG-4,
           AG-8, S-16, S-17; Ketan: architecture.md, AG-5, AG-6, AG-7, S-18).
checks:    Documentation only; no code or tests changed. git log in a fresh clone of the new
           repository shows 31 commits ending at bb755b7.
evidence:  docs/plans/implementation_plan_v2.md; A-8 (company setup decided 2026-11-15)
risk:      The new scope (S-15 to S-18) rests on assumptions A-8 to A-10, not interviews. The
           GDPR rules had no legal review (A-9). The README, report/build_report.py REPO_URL and
           the M1 report PDF still name the old repository where they describe Milestone 1;
           the report should be rebuilt with the new URL before the final submission. The
           commit that adds this entry is not named here.

## Entry 26
artifact:  docs/design/compliance-sources.md (new); docs/design/AG-4.md rewritten with a cited
           rule table; citations added to docs/design/architecture.md, S-9.md, AG-9.md,
           evidence/evidence_log.md (A-9), docs/proposal_followup.md, and a correction note in
           docs/plans/implementation_plan_v2.md §4.2. Branch docs/agent-redesign, PR #1.
           Commit: 4d9c365 (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-15
prompts:   X (project thread): "for GDPR rules use publicly available official documentation"
review:    Not yet reviewed by a team member. Sources read: EUR-Lex (EU GDPR),
           legislation.gov.uk (UK GDPR, DPA 2018 Sch 1, Data (Use and Access) Act 2025 s.80),
           EDPB Guidelines 05/2020, ICO guidance pages, European Commission transfer pages.
           Corrections: UK Arts 22A–22D replace Art 22 (in force 5.2.2026); age, photo and
           marital-status redaction relabelled as a company choice (Recital 51, Art 4(14));
           Art 13 notice contents added; erasure legal limit stated as "without undue delay",
           at the latest one month (ICO); UK Sch 1 condition, appropriate policy document,
           legitimate interests assessment, DPIA and processor contracts named as pre-launch
           steps; UK Art 6(1)(ea) recognised legitimate interests ruled out for recruitment.
checks:    Documentation only; no code or tests changed.
evidence:  docs/design/compliance-sources.md
risk:      Some texts were not re-read in full (EU Art 9(1), 12(3), 44–46 and 88 on EUR-Lex;
           UK Art 12A; ICO recruitment sub-pages); they are listed in compliance-sources.md §3.
           ICO recruitment and erasure guidance is under review after the DUAA. Recital 71's
           wording needs a re-check. Not legal advice.

## Entry 27
artifact:  README.md: new status table, end-to-end architecture diagram, document workflow
           diagram, other workflows, agent table with names, offices and data protection
           section. Agent names added to docs/design/AG-1.md to AG-9.md titles and the agent
           table in docs/design/architecture.md: Conductor (orchestrator), Porter (AG-1),
           Sentinel (AG-2), Scribe (AG-3), Warden (AG-4), Scout (AG-5), Gauge (AG-6),
           Narrator (AG-7), Herald (AG-8), Sweeper (AG-9). Branch docs/agent-redesign, PR #1.
           Commit: d2147c7 (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-15
prompts:   X (project thread): "update the readme.md, include the end-end architecture,
           workflow and also include what each Agent does and give each agent a name."
review:    Not yet reviewed by a team member. Names were chosen by Claude; the team may
           rename them.
checks:    Documentation only. Diagrams are Mermaid, which GitHub renders.
evidence:  docs/design/architecture.md; AG-1.md to AG-9.md
risk:      The README describes the planned final-phase design; it states that it is not
           built yet. The commit that adds this entry is not named here.

## Entry 28
artifact:  AGENTS.md: removed the Code conventions line "No network calls, LLM calls, or
           databases in Milestone 1. Use the in-memory store." PR #2, merge commit 3414ae2.
           Commit: e923f38; ledger commit: a806f70 (SHAs added 2026-12-05 from the commit messages;
           LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-14
prompts:   Aditya: "since we are building for the final phase, remove the 'No LLMs,
           Database, for milestone 1' line from code conventions in Agents.md file."
review:    Merged at Aditya's request without a second member's review; review pending.
checks:    python -m pytest -q → 4 passed, 3 skipped.
evidence:  docs/plans/implementation_plan_v2.md §3.5; docs/design/architecture.md
risk:      AGENTS.md no longer says tests must fake the LLM and other outside services, or
           which agents may call an LLM. Those rules are only in docs/design/AG-4, AG-5,
           AG-7 and architecture.md until a convention line is added.

## Entry 29
artifact:  docs/plans/implementation_plan_v2.md: review fixes. Upload reliability measure is
           PDF and DOCX only (JPEG only if S-14 ships); scanner-down, Scout retry and UK
           Arts 22A–22D wording aligned with AG-2 R4, AG-5 R3, AG-4 and architecture.md;
           Q-12 access rule and cross-border tests marked as waiting on Q-12; §6 cites
           Q-10 to Q-15 and A-8; §2 goals for S-15 to S-18 and AC-34; §1 "Now" column;
           ERASURE_MAX_MINUTES and MAX_UPLOAD_MB listed as proposed. docs/proposal_followup.md:
           new row for the JPEG narrowing. PR #4, merge commit a87d901.
           Commit: 3c1d5c4; ledger commit: 5867ae3 (SHAs added 2026-12-05 from the commit messages;
           LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-14
prompts:   Aditya: "review the implementation.md file", then "ignore anything that needs
           team reviews as this is a clone of the original project", then "yes, commit and
           merge it".
review:    Reviewed by Aditya in the session; merged at Aditya's request (personal clone).
checks:    Documentation only. python -m pytest -q → 4 passed, 3 skipped.
evidence:  docs/design/AG-1.md, AG-2.md, AG-4.md, AG-5.md, architecture.md;
           evidence/evidence_log.md (A-8, Q-10 to Q-15); backlog/backlog.md
risk:      The JPEG narrowing changes a proposal success measure; the report must say so.
           ERASURE_MAX_MINUTES and MAX_UPLOAD_MB still need A entries before they are built.

## Entry 30
artifact:  requirements.txt: added pydantic 2.14.2, sqlalchemy 2.1.6, alembic 1.20.1,
           psycopg[binary] 3.3.6, jinja2 3.1.6, python-multipart 0.0.32, itsdangerous 2.2.0,
           argon2-cffi 25.1.0, pypdf 6.21.4, python-docx 1.2.0, clamd 1.0.2, ruff 0.17.3.
           Existing pins unchanged. Branch deps/phase0-packages (plan v2 Phase 0, step 1).
           Commit: e6283f9 (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-14
prompts:   Aditya: "start with step 1, add the packages", then "yes, commit and merge it
           with the ledger entry".
review:    Reviewed by Aditya in the session; merged at Aditya's request (personal clone).
checks:    Python 3.12 venv: pip check → no broken requirements; python -m pytest -q →
           4 passed, 3 skipped, 1 warning (anyio deprecation inside starlette's TestClient).
           Each version is the newest release at least 14 days old on PyPI.
evidence:  docs/plans/implementation_plan_v2.md §3.5
risk:      clamd has had no release since 2014; it imports on 3.12, and AG-2 can speak the
           clamd socket protocol directly if it breaks. ruff check reports 3 existing
           findings (tests/ imports, report/build_report.py) under a non-repo config; a repo
           ruff config comes with CI. No LLM SDK or pytesseract yet (LLM mocked; OCR stretch).
           The system python3 is 3.9.6; use the 3.12 .venv.

## Entry 31
artifact:  Plan v2 Phase 0, step 2: settings and the PostgreSQL database layer. New:
           src/jobsboard/settings.py; src/jobsboard/db/ (engine.py, models.py, stores.py with
           SqlApplicationStore, migrations/ with revision 0001 creating `applications`);
           alembic.ini; root conftest.py (points tests at JOBSBOARD_TEST_DATABASE_URL and
           migrates it); tests/test_db_store.py; .env.example. Changed: pipeline.py
           (ApplicationRepository protocol; private _put renamed save), api.py (one
           transaction per request via a FastAPI dependency), .gitignore (.env), README.md
           (Database setup). Branch phase0/db-layer.
           Commit: 4839332 (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-15
prompts:   Aditya: "start step 2", then "go ahead with the plan" (after the plan was shown
           and two choices answered: Postgres always for tests; Aditya creates the database),
           then "yes, commit and merge it with the ledger entry".
review:    Plan approved by Aditya before editing; merged at Aditya's request (personal clone).
checks:    alembic upgrade head, downgrade base, upgrade head → all ran, current 0001 (head).
           python -m pytest -q → 5 passed, 3 skipped, 1 warning. Dev database had 0 rows
           after the test run (tests use jobsboard_test). Manual restart check with uvicorn:
           application moved to Screened, 409 on Screened → Offer, still Screened after
           the server was stopped and started again.
evidence:  docs/plans/implementation_plan_v2.md §3.5–§3.7, §5 Phase 0 step 2;
           docs/design/S-1.md (D3, D10, R4)
risk:      S-1.md D3 still says the store is in memory; the API now uses PostgreSQL and the
           in-memory store remains for domain use. tests/test_db_store.py is an
           infrastructure test written by Claude, not an AC test. posting_id is not a
           foreign key until S-6 adds postings. No Docker Compose yet (Docker not installed).
           Tests need a running PostgreSQL and a filled-in .env.

## Entry 32
artifact:  Plan v2 Phase 0, step 3: the Conductor (S-18 workflow runner). New:
           src/jobsboard/agents/base.py (AgentStatus, AgentResult, Agent, AgentContext);
           src/jobsboard/orchestrator/ (workflows.py, models.py, runner.py, views.py);
           src/jobsboard/worker.py; migration 0002 (workflow_runs, workflow_steps, jobs);
           tests/test_conductor.py (R1–R6 and queue, dummy agents); tests/test_s18_workflow.py
           (AC-31 to AC-33, skipped until the agents exist). Changed: api.py
           (GET /applications/{id}/workflow), settings.py (STEP_MAX_ATTEMPTS = 3,
           STEP_BACKOFF_SECONDS = (10, 60), JOB_LOCK_SECONDS = 300), db/stores.py
           (application_exists), migrations/env.py, docs/design/architecture.md (D4, D5,
           R2 wording, §5 cascade note, §4.3, §9). Branch phase0/conductor.
           Commit: 5241d71 (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-15
prompts:   Aditya: "start step 3"; answered three questions (Conductor passes outputs;
           plain subject id; AC tests written now, skipped); "yes" to the plan; "yes,
           commit and merge it with the ledger entry".
review:    Plan approved by Aditya before editing; merged at Aditya's request (personal clone).
checks:    alembic upgrade head, downgrade base, upgrade head → all ran, current 0002 (head).
           python -m pytest -q → 19 passed, 6 skipped, 1 warning. Two deliberate breaks
           (STEP_MAX_ATTEMPTS = 2; R5 skip disabled) each made the matching tests fail.
           ruff check --isolated on new code → clean. python -m jobsboard.worker --once → exit 0.
evidence:  docs/design/architecture.md §4.1, §4.3, §5–§9; backlog AC-31 to AC-33;
           docs/plans/implementation_plan_v2.md §3.4, §5 Phase 0 step 3
risk:      D4 and D5 are design decisions made in this session (recorded in architecture.md).
           JOB_LOCK_SECONDS = 300 is an engineering choice, not from a design doc. The
           workflow endpoint has no login check until step 5. AC-31 to AC-33 bodies use
           a `_given` setup helper that is not designed yet. Not built: the real-worker
           integration test (D1) and the §7 rule that a posting-change run waits for an
           unfinished document run.

## Entry 33
artifact:  Plan v2 Phase 0, step 4: adapters for outside services. New:
           src/jobsboard/adapters/storage.py (Storage interface, LocalDiskStorage with a
           2 GiB total cap and StorageFull; areas uploads/, quarantine/, clean/),
           adapters/clamav.py (Scanner per AG-2 §4, ClamdScanner, FakeScanner,
           ScannerUnavailable), adapters/llm.py (LLMClient, ScriptedLLM, LLMUnavailable; no
           real provider), adapters/context.py (build_context, fake_context);
           tests/test_adapters.py. Changed: agents/base.py (typed AgentContext: storage,
           scanner, llm), worker.py (real services), settings.py (JOBSBOARD_STORAGE_DIR,
           JOBSBOARD_STORAGE_MAX_BYTES, CLAMD_HOST, CLAMD_PORT, CLAMD_TIMEOUT_SECONDS),
           .gitignore (var/), .env.example, README.md, docs/plans/implementation_plan_v2.md
           (local disk only, 2 GiB cap, no cloud), tests/test_s18_workflow.py (AC-31 skip
           reason). Branch phase0/adapters.
           Commit: 28fb4ab (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-15
prompts:   Aditya: "start step 4"; "for testing purposes use local disk storage not to
           exceed more than 1gb instead of Cloud storage"; "increase the local storage limit
           to 2gb"; "yes, go ahead"; "yes, commit and merge it with the ledger entry".
review:    Plan approved by Aditya before editing; merged at Aditya's request (personal clone).
checks:    python -m pytest -q → 47 passed, 7 skipped, 1 warning (the live ClamAV test is
           skipped: no clamd on this machine). ruff check --isolated on new code → clean.
           python -m jobsboard.worker --once → exit 0.
evidence:  docs/design/AG-2.md §4 (Scanner); AG-1, AG-3, AG-5, AG-9 §4 and §6;
           docs/design/architecture.md §4.1, R8; docs/plans/implementation_plan_v2.md §3.5
risk:      No cloud storage is a scope decision by Aditya (2026-11-15). The 2 GiB cap can be
           overshot by one file when two processes save at once. What Porter (AG-1) does on
           StorageFull is not designed yet. ClamdScanner is untested against a real clamd
           here. No real LLM client until Q-13; OCR waits for S-14.

## Entry 34
artifact:  10 MB per-file upload cap. src/jobsboard/settings.py (MAX_UPLOAD_MB, default 10,
           counted as MiB; max_upload_bytes()), adapters/storage.py (FileTooLarge; every
           save checks max_file_bytes before the 2 GiB total), adapters/context.py,
           tests/test_adapters.py (3 new tests). Docs: evidence/evidence_log.md new A-12;
           backlog/backlog.md settings table; docs/plans/implementation_plan_v2.md §6 row
           marked decided; .env.example; README.md. Branch phase0/upload-size-cap.
           Commit: e2e7cc3 (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-15
prompts:   Aditya: "before you start step 5, cap the max size of any file that is being
           uploaded to 10mb per file"; "yes, go ahead"; "yes, commit and merge it with the
           ledger entry".
review:    Plan approved by Aditya before editing; merged at Aditya's request (personal clone).
checks:    python -m pytest -q → 50 passed, 7 skipped, 1 warning. ruff check --isolated →
           clean. python -m jobsboard.worker --once → exit 0.
evidence:  A-12 (new); docs/design/AG-1.md R2 and D1; docs/design/S-8.md D1
risk:      "10 MB" is read as 10 MiB (10,485,760 bytes), matching the 2 GiB cap's units.
           The setting MAX_UPLOAD_MB is no longer open; A-12 is a team decision, not
           interview evidence. Porter (AG-1) must still map FileTooLarge to reject
           "too_large" when it is built.

## Entry 35
artifact:  Docker Compose; the database moves into Docker. New: Dockerfile (python:3.12.15-slim,
           non-root), compose.yaml (db postgres:18.4 on 127.0.0.1:5433, clamd
           clamav/clamav-debian:1.5.3 on 127.0.0.1:3310, migrate, app on 127.0.0.1:8000,
           worker; volumes pgdata, clamav-db, storage), docker/db-init/01-test-database.sql
           (creates jobsboard_test), .dockerignore. Changed: .env.example (COMPOSE_DB_PASSWORD;
           URLs on port 5433), README.md (requirements, Database setup, Run with Docker,
           tests, architecture text and diagram), docs/design/architecture.md (new §4.5
           Deployment), docs/design/S-1.md (D3 superseded: PostgreSQL in Docker),
           docs/plans/implementation_plan_v2.md (stack table, Phase 0 step 2, deploy step).
           Branch phase0/docker.
           Commit: 1931201 (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-15
prompts:   Aditya: "do the Docker step first"; "make sure you update any readme or design
           docs to show DB is hosted within Docker and not locally."; "yes, go ahead";
           "yes, commit and merge it with the ledger entry".
review:    Plan approved by Aditya before editing; merged at Aditya's request (personal clone).
checks:    docker compose build and up -d → db, clamd, app healthy; migrate exited 0; worker
           running; jobsboard at 0002. python -m pytest -q → 51 passed, 6 skipped, 1 warning;
           the live ClamAV test ran and passed (EICAR detected). Test rows went to the Docker
           database (18 → 36) while the Mac PostgreSQL stayed at 138. Through the app
           container: move 200, invalid move 409, workflow page answered, application still
           Screened after docker compose restart.
evidence:  docs/plans/implementation_plan_v2.md §3.5, §5 Phase 0 step 2; docs/design/architecture.md
risk:      The Docker database is published on 5433 because the Mac's PostgreSQL 18 still
           holds 5432; that install is no longer used but was not removed. Image tags are
           pinned to the newest release at least 14 days old. COMPOSE_DB_PASSWORD is a
           development password kept in .env. The S-1 endpoints and workflow page are still
           open until step 5 (login).

## Entry 36
artifact:  Plan v2 Phase 0, step 5: accounts, roles and sign-in. New: src/jobsboard/auth/
           (models.py: offices, users, sessions, Role; passwords.py: argon2, 12-character
           minimum; service.py: authenticate, sessions stored as SHA-256 hashes, 8-hour expiry;
           web.py: POST /auth/login, POST /auth/logout, GET /auth/me, CurrentUser,
           require_role; admin.py: HR account functions); src/jobsboard/seed.py (Example Group:
           New York HQ US, London GB, Dublin IE; 6 demo staff); src/jobsboard/users.py (HR
           admin command); migration 0003; tests/test_auth.py. Changed: api.py (stage move,
           pipeline view and workflow page recruiter-only; 401/403 bodies), settings.py,
           migrations/env.py, root conftest.py (seeds the test database; sign_in fixture);
           sign-in lines only in tests/test_s1_pipeline.py, test_s3_ranking.py (AC-8),
           test_conductor.py, test_s18_workflow.py; .env.example; docs/design/S-1.md (new D5),
           docs/design/architecture.md (§4.4, §5), evidence/evidence_log.md (A-8 names Aditya),
           docs/plans/implementation_plan_v2.md, README.md. Branch phase0/auth.
           Commit: 18dbaf4 (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-15
prompts:   Aditya: "start step 5"; answered three questions (login now and tests sign in;
           HR-created accounts only; Dublin as the EU office); "start step 5" (go-ahead);
           "yes, commit and merge it with the ledger entry".
review:    Plan approved by Aditya before editing; merged at Aditya's request (personal clone).
checks:    alembic 0003 upgrade, downgrade, upgrade on the Docker database → all ran.
           python -m pytest -q → 69 passed, 6 skipped, 1 warning. A test found that an
           expired session was not deleted (the refusal rolled back the delete); fixed.
           curl against the app container: signed-out move 401, wrong password 401,
           applicant move 403, recruiter move 200, logout 204, old cookie 401. Seed run twice:
           3 offices and 6 users, then no changes. ruff check --isolated → clean.
evidence:  A-4, A-8; docs/design/architecture.md §4.4, §5; backlog AC-10, AC-29, AC-30
risk:      S-1 AC tests now include a sign-in step (expected values unchanged), approved by
           Aditya. The 12-character password minimum, 8-hour sessions and cookie settings are
           engineering choices. No login rate limiting, password reset or HTML sign-in page
           yet. Creating an application stays open until S-7. The demo password lives in .env.

## Entry 37
artifact:  Security fixes found by Trivy, and accepted risks. requirements.txt: fastapi
           0.115.6 → 0.162.0, starlette 1.10.0 pinned directly, pytest 8.3.4 → 9.2.0.
           Dockerfile: installs Debian security updates during the build; removes pip after
           installing (pip and its bundled urllib3, msgpack and pkg_resources had fixable
           vulnerabilities); HEALTHCHECK for the app. compose.yaml: image health check
           disabled for migrate and worker. New acceptedrisk.md: the 206 findings (92 CVEs)
           with no fix, why each is accepted, review by 2026-12-15, and the approval.
           Branch deps/security-fixes.
           Commit: f478b7c (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-15
prompts:   Aditya: "start with CI but I would also like to include Trivy for all PRs ...";
           "go with option A" (fix in a separate PR first); "before comitting if any
           vulenrabilities do not have a fix, create an acceptedrisk.md file and make a note
           why risk is accepted and who approved the risk includig date and time";
           "I approve the risks".
review:    Risks approved by Aditya Pothuri, 2026-11-15 21:32 UTC (recorded in
           acceptedrisk.md); merged at Aditya's request (personal clone).
checks:    Local Trivy 0.76.1, same scans as the coming CI: repository clean (was 1 MEDIUM
           pytest, 1 LOW no HEALTHCHECK); image blocking findings 7 → 0, findings with a fix
           → 0, 206 without a fix remain, no secrets. gitleaks v8.30.1 over the full history
           (40 commits): no leaks. python -m pytest -q → 69 passed, 6 skipped, 1 warning
           (Starlette suggests httpx2). Docker stack rebuilt: app healthy, migrate exited 0,
           recruiter sign-in 200; FastAPI 0.162.0 and Starlette 1.10.0 in the container.
evidence:  acceptedrisk.md; Trivy JSON reports (local, not committed)
risk:      FastAPI 0.115 → 0.162 is a large jump; covered by the full test suite only. The
           image no longer contains pip, so nothing can be pip-installed in a running
           container. 206 Debian findings stay until Debian ships fixes; CI (next PR) will
           fail once any HIGH/CRITICAL gets a fix.

## Entry 38
artifact:  CI with Trivy. New: .github/workflows/ci.yml (jobs lint, test with PostgreSQL
           18.4 and ClamAV 1.5.3 services, security with Trivy 0.76.1 on the repository and the
           built image, record after merges to main; every action pinned to a commit SHA),
           .github/scripts/scan_summary.py (summary table and gate: any secret, or HIGH or
           CRITICAL with a fix), ruff.toml (repository lint rules), .trivyignore,
           scanresults.md (one entry per CI run on main). Changed: README.md (CI and security
           checks), docs/plans/implementation_plan_v2.md (Phase 0 item 1 done).
           Branch phase0/ci.
           Commit: 2faa2c5 (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-15
prompts:   Aditya: "start with CI but I would also like to include Trivy for all PRs to check
           for vulnerabilities, ensuring no secrets in code, etc"; answered two questions (fail
           on fixable HIGH and CRITICAL; one-time history scan); "create scanresults.md and post
           each run's summary to it"; "go with option 1" (record on main); "yes, go ahead".
review:    Plan approved by Aditya before editing; merged at Aditya's request after CI passed
           (personal clone).
checks:    Local: ruff check . → clean; actionlint 1.7.7 → clean; python -m pytest -q → 69
           passed, 6 skipped; scan_summary.py gate on the latest local Trivy scans → pass.
           The PR's own CI run is reported in the PR.
evidence:  docs/plans/implementation_plan_v2.md §3.5, §5 Phase 0 item 1; acceptedrisk.md
risk:      The record job pushes to main with the workflow token (contents: write, that job
           only); if branch protection is turned on, it needs an exception. The repository is
           private, so Trivy results are not in GitHub's Security tab. Branch protection is not
           turned on yet.

## Entry 39
artifact:  Design docs S-6 (post a job), S-7 (apply) and S-4 (fit score), each gap-checked:
           docs/design/S-6.md, S-7.md, S-4.md; S-6/S-7/S-4-gap-check-reply.md (verbatim);
           S-6/S-7/S-4-gap-adjudication.md. Acceptance tests written before code and skipped:
           tests/test_s6_postings.py (AC-11, AC-12 restart test), tests/test_s7_apply.py
           (AC-13), tests/test_s4_fit_score.py (AC-9). evidence/evidence_log.md: A-13 (one
           application per employee per posting), Q-16 (may recruiters and hiring managers
           apply). docs/design/S-1.md: OQ-4 answered by A-13. traceability.csv: rows for AC-9,
           AC-11 to AC-13 and AC-31 to AC-33 filled in. ruff.toml: jobsboard is first-party.
           README.md and docs/plans/implementation_plan_v2.md updated. Branch design/s6-s7-s4.
           Commit: faadfd1 (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-15; gap checks by three
           fresh Claude Opus 5.5 subagents with prompts/gap_check_prompt.md verbatim.
prompts:   Aditya: "move on to the S-6, S-7 and S-4 design docs"; answered three questions
           (JSON API now, pages later; block duplicate applications; use subagents for the gap
           check); "yes, go ahead"; "yes, commit and merge it with the ledger entry".
review:    Plan approved by Aditya before writing. The adjudications are marked "for review by
           Aditya Pothuri" (not yet reviewed). Merged at Aditya's request after CI (personal clone).
checks:    Gap checks: S-6 46 questions, S-7 38, S-4 35; 117 real gaps decided in the docs,
           2 answered, no new open question beyond Q-16. S-4 R6 examples and scores (65, 0, 30,
           70) checked with a throwaway implementation. python -m pytest -q → 69 passed,
           10 skipped (4 new AC tests). ruff check . → clean.
evidence:  E-10, E-11, E-13, E-16, E-17; A-4, A-5, A-11, A-13; backlog AC-9, AC-11 to AC-13
risk:      Two subagents were given the copy of AGENTS.md loaded at session start (with the
           removed Milestone 1 line); noted in the adjudications. When S-7 is built, the S-1
           tests' setup changes (S-7 D4, approved). AC-12 needs the Docker database running.
           S-4 builds on S-6 and S-7, which must be built first.

## Entry 40
artifact:  S-6 build, task 1 (AC-11). New: src/jobsboard/postings.py (make_draft,
           normalize_skills, InvalidPosting, PostingNotFound, OfficeNotFound),
           src/jobsboard/db/postings.py (postings and posting_skills tables; create, board,
           detail, close), migration 0004, tests/test_s6_rules.py (31 tests for S-6 §5 to §7).
           Changed: src/jobsboard/api.py (POST /postings, GET /postings, GET /postings/{id},
           POST /postings/{id}/close; injectable clock), migrations/env.py, and the AC-11 skip
           marker removed from tests/test_s6_postings.py. Branch build/s6-postings.
           Commit: f09c4ec (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-15
prompts:   Aditya: "start building S-6"; "yes, go ahead and remove the AC-11 skip marker";
           "yes" (commit and merge; remove the AC-12 skip marker in task 2).
review:    Plan approved by Aditya before editing; skip marker removed at Aditya's explicit
           instruction; merged at Aditya's request after CI (personal clone).
checks:    test_ac11_recruiter_posts_job_board_lists_level_and_location passes. python -m
           pytest -q → 101 passed, 9 skipped, 1 warning; test_s6_rules.py passed 3 runs in a row
           (the first version failed on a second run because of postings left by earlier runs;
           fixed). Migration 0004 up, down, up; Docker stack migrated to 0004. curl against the
           app container: create (repeat skill dropped), board, applicant 403, close. ruff → clean.
evidence:  docs/design/S-6.md; backlog AC-11; E-10, E-16
risk:      The test database keeps postings from every run (tests isolate by unique ids and by
           time). One demo posting ("Risk Analyst", closed) is in the development database.
           AC-12 is still skipped (task 2).

## Entry 41
artifact:  S-6 build, task 2 (AC-12): AC-12 skip marker removed from tests/test_s6_postings.py,
           and its now-unused `import pytest` removed (no test or expected value changed).
           docs/design/S-6.md status: built, AC-11 and AC-12 pass.
           docs/plans/implementation_plan_v2.md: S-6 built. Branch build/s6-ac12.
           Commit: 034121d (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-15
prompts:   Aditya: "yes" (remove the AC-12 skip marker in task 2); "yes, commit and merge it
           with the ledger entry".
review:    Skip marker removed at Aditya's explicit instruction; merged at Aditya's request after
           CI (personal clone).
checks:    test_ac12_posting_survives_server_restart passes with no code change (a separate
           uvicorn process posts, stops, a new process reads the identical posting). python -m
           pytest -q → 102 passed, 8 skipped, 1 warning. ruff check . → clean.
evidence:  docs/design/S-6.md R5, §9; backlog AC-12
risk:      AC-12 needs the Docker database running (and the CI test service). S-6 is complete;
           S-7 builds on it and changes the S-1 tests' setup (S-7 D4).

## Entry 42
artifact:  S-7 build (AC-13). New: src/jobsboard/applications.py (apply in R7 order, savepoint and
           unique constraint for R6, applications_of, AlreadyApplied, PostingNotOpen), migration
           0005 (applied_at; foreign keys to postings and users; unique (posting_id,
           applicant_id); deletes pre-S-7 rows with made-up ids and their workflow runs),
           tests/test_s7_rules.py (17 tests). Changed: src/jobsboard/api.py (apply is
           applicant-only, takes the applicant from the session, ignores any JSON object body
           with or without Content-Type; GET /me/applications), db/models.py, db/stores.py,
           conftest.py (new_application helper). Test setup only, approved by Aditya:
           tests/test_s1_pipeline.py (S-7 D4), test_s3_ranking.py (AC-8), test_conductor.py,
           test_db_store.py, test_auth.py; AC-13 skip marker removed; imports those changes left
           unused removed. docs/design/S-7.md status built; plan updated. Branch build/s7-apply.
           Commit: 64eca36 (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-15
prompts:   Aditya: "start building S-7"; "yes, go ahead" (code, test-setup changes, AC-13 skip);
           "yes, commit and merge it with the ledger entry".
review:    Plan approved by Aditya before editing; merged at Aditya's request after CI (personal clone).
checks:    AC-13 passes; AC-1 to AC-4, AC-11, AC-12 pass with expected values unchanged (only two
           setup assertions added). python -m pytest -q → 120 passed, 7 skipped, 1 warning;
           test_s7_rules.py passed twice in a row, including a real race (B waits on the unique
           constraint, then gets already_applied naming A). Migration 0005 up, down, up; Docker
           stack at 0005; curl: apply 201, again 409 already_applied, my list, recruiter 403.
           ruff → clean. A test found FastAPI refused a body without Content-Type (S-7 §4 allows
           it); the endpoint now parses the body itself.
evidence:  docs/design/S-7.md; backlog AC-13; E-16, E-17; A-13
risk:      Migration 0005's downgrade does not restore the deleted pre-S-7 rows (test leftovers
           only). Only the applicant role may apply until Q-16. Consent (S-16) and jurisdiction
           (S-17) are not yet part of applying.

## Entry 43
artifact:  S-4 build (AC-9): fit score. New: src/jobsboard/scoring.py (score: R1 to R5 with exact
           fractions, halves round up; find_skills: R6 whole-word matching; SCORER_VERSION),
           src/jobsboard/db/scores.py (scores table, save_score insert-or-replace, score_view),
           migration 0006, tests/test_s4_rules.py (30 tests). Changed: src/jobsboard/api.py
           (GET /applications/{id}, recruiter only), settings.py (W_REQ = 7/10, W_PREF = 3/10,
           checked to sum to 1), migrations/env.py; AC-9 skip marker removed and its now-unused
           pytest import dropped; docs/design/S-4.md status built; plan updated.
           Branch build/s4-fit-score.
           Commit: e663146 (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-15
prompts:   Aditya: "yes" (plan S-4); "yes" (build, remove the AC-9 skip marker); "yes, commit
           and merge it with the ledger entry".
review:    Plan approved by Aditya before editing; skip marker removed at Aditya's instruction;
           merged at Aditya's request after CI (personal clone).
checks:    test_ac9_application_shows_matched_missing_and_fit_score passes. python -m pytest -q →
           151 passed, 6 skipped, 1 warning. A deliberate break (Python round() on floats) made
           the rounding test fail. Migration 0006 up, down, up; Docker stack at 0006; curl: an
           unscored application shows nulls and empty lists to a recruiter, 403 to the applicant.
           ruff → clean.
evidence:  docs/design/S-4.md; backlog AC-9; E-11, E-13; A-5, A-11
risk:      Nothing scores applications automatically yet: Gauge (AG-6) and Scout (AG-5) come in
           Phase 1. The S-3 ranked list still waits on Q-6. Synonyms (Q-9) are not matched.

## Entry 44
artifact:  Gap checks for S-8, AG-1 (Porter), AG-2 (Sentinel) and AG-3 (Scribe), and their
           acceptance tests. docs/design/S-8.md, AG-1.md, AG-2.md, AG-3.md revised;
           *-gap-check-reply.md (verbatim) and *-gap-adjudication.md for each. New skipped tests:
           tests/test_s8_upload.py (AC-14), tests/test_s15_security_scan.py (AC-21 to AC-23).
           evidence/evidence_log.md: A-14 (refuse uploads when storage is full; email
           ALERT_EMAIL_TO at 80% daily and when full hourly). docs/design/architecture.md:
           document workflow subject and workflow page. traceability.csv rows filled; plan
           updated. Branch design/s8-ag1-ag3-gapcheck.
           Commit: 7643d0f (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-15; gap checks by four fresh
           Claude Opus 5.5 subagents with prompts/gap_check_prompt.md verbatim (session restarted
           first so they had the current AGENTS.md).
prompts:   Aditya: "yes" (plan the gap checks); "yes" after /restart; answers: email alert when
           storage is full, any recruiter may download until Q-12, latest clean resume counts
           (max 5), DOCX risks = macros, ActiveX, OLE, external links; refuse the upload and alert
           one admin address; warn at 80%; "yes, commit and merge it with the ledger entry".
review:    Decisions taken by Aditya in the session; adjudications marked for review by Aditya
           Pothuri (not yet reviewed). Merged at Aditya's request after CI (personal clone).
checks:    182 questions (S-8 50, AG-1 36, AG-2 53, AG-3 43): 171 real gaps decided, 11 answered;
           Q-12 and Q-14 kept open. python -m pytest -q → 151 passed, 10 skipped, 1 warning.
           ruff check . → clean.
evidence:  E-18; A-10, A-12, A-14; backlog AC-14, AC-21 to AC-23
risk:      Design change made during adjudication, for Aditya's review: type, encryption and
           damage refusals moved from Porter to Sentinel, after the malware scan, so AC-21's
           EICAR file is scanned. The download rule is interim until Q-12. Email alerts add SMTP
           settings and a Mailpit container (built later). PDF decompression bombs rely on
           pypdf's limits (known gap).

## Entry 45
artifact:  S-8 build, task 1 (AC-14): resume upload. New: src/jobsboard/documents.py (filename
           cleaning, status, refusal messages, errors), src/jobsboard/db/documents.py and
           migration 0007 (documents table; per-agent column writes), agents/intake.py (Porter,
           AG-1 in full), agents/security_scan.py (Sentinel R1 malware first, R2 type, R6 to R8),
           agents/extraction.py (Scribe, AG-3 in full), orchestrator/document_workflow.py (intake,
           security_scan, extraction; subject = document). Changed: api.py (upload, list,
           download; workflow page includes document runs), orchestrator/views.py, worker.py
           (registers the workflow), adapters/clamav.py (FakeScanner.eicar_aware), migrations
           env.py, conftest.py (agent fixtures). Tests: AC-14 skip removed (approved);
           tests/agents/test_ag1_intake.py and test_ag3_extraction.py (27 contract tests, written
           before the agent code); tests/test_s8_rules.py (27). docs: S-8 status, plan.
           Branch build/s8-ac14.
           Commit: f46aabf (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-15
prompts:   Aditya: "yes" (plan AC-14 task); "yes, go ahead and remove the AC-14 skip marker";
           "yes, commit and merge it with the ledger entry".
review:    Plan approved by Aditya before editing; merged at Aditya's request after CI (personal clone).
checks:    test_ac14_docx_upload_hash_matches passes. python -m pytest -q → 206 passed, 9 skipped,
           1 warning (two runs). Migration 0007 up, down, up; Docker at 0007. Live through Docker
           with the real worker and ClamAV 1.5.3: a DOCX came back clean, current, download hash
           equal; the EICAR file was refused "file refused: failed security scan" and never
           extracted. ruff → clean.
evidence:  docs/design/S-8.md, AG-1.md, AG-2.md, AG-3.md; backlog AC-14; E-18; A-10, A-12
risk:      Sentinel R3 to R5 (encrypted, corrupt, zip bomb, active content) are not built yet, so a
           macro DOCX would pass today; AC-21 to AC-23 stay skipped until the next task. Storage
           alert emails (A-14) not built yet. One contract-test expectation of mine was corrected
           (a DOCX section break leaves one empty line, as AG-3 R4 says). The upload is buffered by
           FastAPI before the 10 MiB check.

## Entry 46
artifact:  S-15 build (AC-21 to AC-23): Sentinel completed. New: src/jobsboard/agents/file_checks.py
           (R3 encrypted, R4 corrupt incl. DOCTYPE refusal, R5a zip bomb with a running
           decompression cap, R5b DOCX active content per D3, R5c PDF active content via pypdf),
           tests/agents/test_ag2_security_scan.py (35 contract tests, written before the checks).
           Changed: agents/security_scan.py (checks run after R1 malware and R2 type; R2 now
           refuses only "unknown" so OLE files reach R3); AC-21 to AC-23 skip markers removed
           (approved); status lines in docs/design/S-8.md, AG-2.md and the plan.
           Branch build/s15-scan-checks.
           Commit: a38b652 (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-15
prompts:   Aditya: "yes" (plan); "yes, go ahead and remove the AC-21 to AC-23 skip markers";
           "yes, commit and merge it with the ledger entry".
review:    Plan approved by Aditya before editing; merged at Aditya's request after CI (personal clone).
checks:    AC-21, AC-22, AC-23 pass; AC-14 still passes. python -m pytest -q → 244 passed,
           6 skipped, 1 warning (two runs). Two of my test fixtures were corrected (zip-bomb ratio
           file too small; EICAR entry compressed so the fake scanner could not see it). Live
           through Docker with the real worker and ClamAV 1.5.3: macro DOCX and JavaScript PDF
           refused as active content, password-protected PDF as encrypted, clean DOCX clean.
           ruff → clean.
evidence:  docs/design/AG-2.md R1 to R8, D3; backlog AC-21 to AC-23; A-10
risk:      PDF decompression bombs rely on pypdf's own limits (AG-2 D4, known gap). The fake
           scanner reads raw bytes only; real ClamAV unpacks archives. Storage alerts (A-14) are
           the last S-8 piece still to build.

## Entry 47
artifact:  Storage alert emails (S-8 R6, A-14); S-8 complete. New: src/jobsboard/adapters/mail.py
           (Mailer, SmtpMailer on smtplib, FakeMailer), src/jobsboard/storage_alerts.py (atomic
           claim per alert kind; "full" at most hourly, 80% warning at most daily; numbers only),
           migration 0008 (storage_alerts), tests/test_storage_alerts.py (10 tests). Changed:
           api.py (alerts run after the response; the 507 carries the "full" alert as a
           background task), settings.py (mail_settings), migrations env.py, compose.yaml (Mailpit
           axllent/mailpit:v1.33.0 on 127.0.0.1:8025; ALERT_EMAIL_TO default alerts@example.com;
           SMTP settings; JOBSBOARD_STORAGE_MAX_BYTES pass-through), .env.example, README.md,
           docs/design/S-8.md (built), plan. Branch build/s8-storage-alerts.
           Commit: c922e8c (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-15
prompts:   Aditya: "do you need the email address for alerts?" (answer: no; Mailpit locally, real
           values only in Aditya's own .env); "yes" (plan); "yes, go ahead"; "yes" (commit and merge).
review:    Plan approved by Aditya before editing; merged at Aditya's request after CI (personal clone).
checks:    python -m pytest -q → 254 passed, 6 skipped, 1 warning (two runs). Migration 0008 up,
           down, up. Live through Docker with Mailpit and a temporary ~121 KB cap: upload 202 (85%),
           507, 507 again; Mailpit received exactly two emails (the 85% warning and "storage is
           full"). Cap restored to 2 GiB. ruff → clean. A test showed the first "full" email read
           "0% full" (the refused file is not counted); the wording now says the upload did not
           fit and shows free space.
evidence:  A-14; docs/design/S-8.md R6, D4
risk:      Real delivery needs SMTP settings in .env (not configured). A failed send keeps its
           time slot, so the next attempt waits for the window. The development database keeps the
           alert times from the live check (they expire within a day).

## Entry 48
artifact:  S-17 design doc (new) and gap checks for S-17 and AG-4 (Warden), with their acceptance
           tests. docs/design/S-17.md (jurisdiction from offices, frozen at apply; privacy-notice
           endpoint; apply requires acknowledging the current notice; recruiter view shows the
           jurisdiction); AG-4.md revised (§6.1 detection rules, tokens, finding kinds and actions,
           review policy, retention, data). S-17/AG-4-gap-check-reply.md (verbatim) and
           -gap-adjudication.md. Skipped tests: tests/test_s17_offices.py (AC-28 to AC-30),
           tests/test_s16_compliance.py (AC-24 to AC-27). evidence_log.md: A-15 (retention 180
           days), A-16 (transfer basis: Dublin EU SCCs, London UK IDTA, intra-group), A-17 (review
           policy); Q-10, Q-11, Q-15 answered. backlog.md retention setting; traceability rows
           AC-24 to AC-30; plan; README map. Branch design/s17-ag4-gapcheck.
           Commit: 1fda04e (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-15; gap checks by two fresh
           Claude Opus 5.5 subagents with prompts/gap_check_prompt.md verbatim.
prompts:   Aditya: "yes" (plan); "yes, go ahead"; answers: retention 6 months for all regions;
           Art 9 and 10 findings held for review, the rest recorded; intra-group SCCs/IDTA;
           privacy@example.com; "yes, commit and merge it with the ledger entry".
review:    Decisions taken by Aditya in the session; adjudications marked for review by Aditya
           Pothuri. Merged at Aditya's request after CI (personal clone).
checks:    89 questions (S-17 43, AG-4 46): 82 real gaps decided, 7 answered; only Q-13 stays
           open (default: no approved LLM provider). python -m pytest -q → 254 passed, 13 skipped,
           1 warning. ruff check . → clean.
evidence:  A-8, A-9, A-15, A-16, A-17; docs/design/compliance-sources.md; backlog AC-24 to AC-30
risk:      A-15 to A-17 are team decisions for a fictional company, not legal advice (A-9). When
           S-17 is built, tests that apply without a notice acknowledgement change their setup
           (S-17 D6; expected values unchanged). Known detection gaps: referees' names, free-form
           addresses, photos.

## Entry 49
artifact:  S-17 built: offices decide the jurisdiction, and applying needs the privacy notice
           acknowledged. New src/jobsboard/compliance/ (jurisdiction.py: Jurisdiction, 30 EEA
           codes, of_country, resolve; notice.py: PROFILE_VERSION, notice_for, version hash).
           Migration 0009 (applications.jurisdiction NOT NULL with SQL back-fill,
           compliance_profile_version, notice_version, notice_ack_at, lawful_basis). Changes to
           models.py, stores.py (create works out the jurisdiction), applications.py (apply checks
           the notice; NoticeNotAcknowledged), api.py (GET /postings/{id}/privacy-notice; 422
           notice_not_acknowledged; jurisdiction in the apply response and application view),
           settings.py (RETENTION_DAYS, PRIVACY_CONTACT_EMAIL), auth/admin.py and seed.py (transfer
           basis, A-16). Tests: skips removed on AC-26, AC-28 to AC-30; new tests/test_s17_rules.py
           (75 tests); conftest acknowledged() helper. S-17.md status and plan. Branch
           build/s17-jurisdiction.
           Commit: e9d0509 (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-15.
prompts:   Aditya: "yes" (plan); "yes, go ahead and remove the skip markers"; approved updating two
           expected values; "yes" (commit and merge).
review:    Aditya approved the plan, the skip removals and both expected-value changes. Merged at
           Aditya's request after CI (personal clone).
checks:    python -m pytest -q → 333 passed, 9 skipped, 1 warning (three runs). ruff check . →
           clean. alembic 0009 up, down, up on the dev database. Live in Docker: a US employee
           applying to a London posting sees the Example Group UK Limited notice with the UK IDTA;
           422 without acknowledgement; 201 with jurisdiction UK; the row holds all frozen values.
evidence:  S-17.md; A-15, A-16; backlog AC-26, AC-28 to AC-30
risk:      Existing tests' setup changed as S-17 D6 planned. Two expected values changed with
           approval: tests/test_auth.py seeded transfer basis (A-16 answers Q-11) and
           tests/test_s7_rules.py apply-response keys (+ jurisdiction). No LLM provider is
           allowed yet (Q-13 open), so the notice names none.

## Entry 50
artifact:  AG-4 Warden built: the compliance step (4th in the document workflow). New
           src/jobsboard/compliance/detect.py (R4, R6, R5 rules per AG-4 §6.1, pure),
           compliance/profiles.py (UK, EU, OTHER profiles for 2026-11-15 with source IDs; R5
           keyword lists), agents/compliance.py (ComplianceAgent: R3 no_notice, R5 hold for UK/EU,
           R7 retention, R8 llm_allowed, R10 re-run). Migration 0010 (documents.redacted_text,
           compliance_findings, applications.retention_until and llm_allowed). Changes:
           db/documents.py, db/models.py, db/postings.py (close sets retention_until),
           orchestrator/document_workflow.py, settings.py (LLM_PROVIDERS = []), notice.py (R8 rule).
           Tests: skips removed on AC-24, AC-25; new tests/agents/test_ag4_compliance.py (58
           tests); conftest new_application gets a notice acknowledgement; test_s17_rules store
           test calls the store directly; test_s8_rules step list. AG-4.md status and plan.
           Branch build/ag4-warden.
           Commit: 3c290e7 (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-15 to 2026-11-16.
prompts:   Aditya: "yes" (plan, including skip removals and the step-list value); "yes" (commit
           and merge).
review:    Aditya approved the plan, the skip removals and the expected-value change. The R5
           keyword lists are for Aditya's review in the PR (AG-4 §6.1). Merged at Aditya's request
           after CI (personal clone).
checks:    python -m pytest -q → 393 passed, 7 skipped, 1 warning (three runs). ruff check . →
           clean. alembic 0010 up, down, up. Live in Docker (worker, ClamAV): a UK resume's
           redacted text had [EMAIL], [PHONE], [DATE OF BIRTH], [SPECIAL CATEGORY]; findings
           date_of_birth and health (redacted); run paused at compliance (special_category).
evidence:  AG-4.md; A-15, A-17; compliance-sources.md; backlog AC-24, AC-25
risk:      Rules-only detection: referees' names, free-form addresses and photos are not detected
           (named gaps); keyword false positives (e.g. "Health informatics") are held for review.
           Expected value changed with approval: tests/test_s8_rules.py step list (+ compliance).
           Setup-only change to tests/test_s17_rules.py not named in the plan (assertion unchanged),
           reported to Aditya. No LLM provider approved (Q-13 open).

## Entry 51
artifact:  AG-5 (Scout) and AG-6 (Gauge) design revised to match what is built, gap-checked and
           adjudicated, with their contract tests. docs/design/AG-5.md (input from Warden's
           output; rules extractor = S-4 find_skills; LLM extractor against ScriptedLLM only, two
           tries then rules; grounding; latest clean resume re-checked under a row lock; new
           skill_extractions table; migration 0011), AG-6.md (score() and save_score; not-current
           stores nothing). AG-5/AG-6-gap-check-reply.md (verbatim) and -gap-adjudication.md.
           Skipped tests: tests/agents/test_ag5_skill_extraction.py (14),
           tests/agents/test_ag6_scoring.py (12). README map; plan. Branch design/ag5-ag6-gapcheck.
           Commit: 7bde87b (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-16; gap checks by two fresh
           Claude Opus 5.5 subagents with prompts/gap_check_prompt.md verbatim.
prompts:   Aditya: "yes" (plan); "yes, go ahead" (both agents; LLM extractor against the test
           double only); "yes" (commit and merge).
review:    Adjudications marked for review by Aditya Pothuri; no new decision from Aditya was
           needed. Merged at Aditya's request after CI (personal clone).
checks:    61 questions (AG-5 33, AG-6 28): 57 real gaps decided, 4 answered. Q-6, Q-9, Q-13
           stay open. python -m pytest -q → 393 passed, 33 skipped, 1 warning. ruff check . →
           clean.
evidence:  S-4.md R6 and §7; S-8.md D2; AG-4.md R8; A-5, A-11
risk:      Two errors in the first revision were caught before commit: AG-5 said "C" is not found
           in "C++" (S-4 R6 finds it; now recorded as a known false positive), and a Gauge test
           expected 0 where S-4 §7 gives 30. Contract tests were written against designed
           interfaces and may need setup fixes at build time (expected values stay).

## Entry 52
artifact:  AG-5 Scout built: the skill_extraction step (5th in the document workflow). New
           src/jobsboard/agents/skill_extraction.py (SkillExtractionAgent; RulesExtractor via S-4
           find_skills; LLMExtractor against ScriptedLLM only, two tries then rules, R3 parsing, R4
           grounding; is_current under a row lock; R7 stored result), src/jobsboard/db/skills.py
           (application_skills, skill_extractions), migration 0011. orchestrator/document_workflow.py
           (step and input builder). Tests: skips removed on AC-27 and
           tests/agents/test_ag5_skill_extraction.py; tests/test_s8_rules.py step list; unused
           import removed from tests/test_s16_compliance.py. AG-5.md status and plan. Branch
           build/ag5-scout.
           Commit: 5e73ec7 (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-16.
prompts:   Aditya: "yes" (plan); "yes, go ahead and remove the skip markers"; "yes" (commit and
           merge).
review:    Aditya approved the plan, the skip removals and the step-list value. Merged at Aditya's
           request after CI (personal clone).
checks:    python -m pytest -q → 409 passed, 17 skipped, 1 warning (three runs). ruff check . →
           clean. alembic 0011 up, down, up. Live in Docker (worker): a US resume ran all five
           steps to done; Java and Spring Boot stored with source rules; PostgreSQL and Kubernetes
           not found.
evidence:  AG-5.md; S-4.md R6; S-8.md D2; AG-4.md R8; A-5
risk:      Expected value changed with approval: tests/test_s8_rules.py step list
           (+ skill_extraction). No setup fixes were needed in the contract tests. The LLM path
           runs only against the test double (Q-13 open); "C" is found in "C++" by the rules
           (S-4 R6, accepted).

## Entry 53
artifact:  AG-6 Gauge built: the scoring step (6th in the document workflow). New
           src/jobsboard/agents/scoring.py (ScoringAgent: S-4 score() with settings weights read
           at run time, save_score, latest-resume re-check under a row lock, never changes the
           stage). orchestrator/document_workflow.py (step and input builder). Tests: skip removed
           on tests/agents/test_ag6_scoring.py; tests/test_s8_rules.py step list. AG-6.md status
           and plan. No migration. Branch build/ag6-gauge.
           Commit: e5efb58 (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-16.
prompts:   Aditya: "yes" (plan); "yes, go ahead and remove the skip marker"; "yes" (commit and
           merge).
review:    Aditya approved the plan, the skip removal and the step-list value. Merged at Aditya's
           request after CI (personal clone).
checks:    python -m pytest -q → 420 passed, 6 skipped, 1 warning (three runs). ruff check . →
           clean. Live in Docker (worker): a US resume ran all six steps to done; the recruiter
           view showed fit_score 50, matched Java and Spring Boot, missing PostgreSQL and
           Kubernetes, meets_minimum false, stage Applied.
evidence:  AG-6.md; S-4.md R1 to R6 and §7; A-5, A-11
risk:      Expected value changed with approval: tests/test_s8_rules.py step list (+ scoring).
           No setup fixes were needed in the contract tests. Tie order in rankings stays open
           (Q-6); AC-32 still needs S-3's ranked-list endpoint.

## Entry 54
artifact:  S-3 built: ranked applicants with a minimum flag. New src/jobsboard/ranking.py
           (Candidate with optional applied_at, RankedEntry, rank_applicants with R1 to R6 and D3
           validation, D5 tie order). api.py: GET /postings/{posting_id}/ranked (recruiter only;
           scored applications ranked from the stored scores; unscored listed last, earliest
           first; Rejected left out). S-3.md (D4 updated, D5, D6, status), AG-6.md OQ-1 pointer,
           evidence_log.md (A-18; Q-6 answered), plan. Tests: skips removed on AC-6 to AC-8; new
           tests/test_s3_rules.py. Branch build/s3-ranking.
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-16.
prompts:   Aditya: "start with S-3"; answers: ties earliest applied first (Q-6); list active
           applications with unscored at the end (S-3 OQ-4); "yes, go ahead and remove the skip
           markers"; "yes" (commit and merge).
review:    Q-6 and OQ-4 decided by Aditya in the session. Aditya approved the plan and the skip
           removals. Merged at Aditya's request after CI (personal clone).
checks:    python -m pytest -q → 439 passed, 3 skipped, 1 warning (three runs). ruff check . →
           clean. Live in Docker (worker): two resumes for a posting requiring Java and kdb+;
           unscored at first; then Java+kdb+ ranked first (70) and Java+SQL second (65, flagged,
           missing kdb+).
evidence:  S-3.md; A-5, A-18; E-11 to E-14; backlog AC-6 to AC-8
risk:      No Withdrawn stage exists yet (AC-16, Q-4), so only Rejected is left out. Q-5 (flag
           override) and Q-9 (synonyms) stay open; nothing depends on them. No pagination.

## Entry 55
artifact:  S-18 AC-31 and AC-32 enabled. tests/test_s18_workflow.py: Given setup written
           (_given_scanner_unreachable, _given_held_for_review); AC-31 uploads as the applicant
           (S-8 R5) and passes the fake context to run_inline through ctx; both functions request
           the fixtures their setup needs; skips removed on AC-31 and AC-32. No assertion changed.
           architecture.md §9 status and plan. No application code changed. Branch
           build/s18-ac31-ac32.
           Commit: 44bd576 (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-16.
prompts:   Aditya: "yes" (plan AC-31 and AC-32); "yes, go ahead and remove the skip markers";
           "yes" (commit and merge).
review:    Aditya approved the plan, including the test-action changes (applicant uploads; ctx
           passed to run_inline) and the skip removals. Merged at Aditya's request after CI
           (personal clone).
checks:    python -m pytest -q → 441 passed, 1 skipped, 1 warning (three runs; the skip is AC-33).
           ruff check . → clean. git diff shows no changed assert line.
evidence:  architecture.md R2, R4; S-8.md R5; AG-2; AG-4; backlog AC-31, AC-32
risk:      AC-31's When part changed (the applicant uploads, ctx passed) because the test predates
           S-8 R5 and the fake adapters; its assertions are unchanged. AC-33 waits for AG-9 and
           S-9.

## Entry 56
artifact:  S-9 (right to erasure) and AG-9 (Sweeper) design revised to match what is built,
           gap-checked and adjudicated, with their tests. docs/design/S-9.md (endpoints, check
           order, hide and freeze, retention trigger, deadline handling, keyed hashes,
           erasure_requests and erasure_audit, migration 0012), AG-9.md (deletion order and
           scope, document runs deleted by subject, counts, idempotency, privacy). S-9/AG-9
           -gap-check-reply.md (verbatim) and -gap-adjudication.md. Skipped tests:
           tests/test_s9_erasure.py (AC-15, AC-34 for UK, EU, OTHER), tests/agents/
           test_ag9_erasure.py (8); AC-33 Given setup written in tests/test_s18_workflow.py
           (still skipped). Traceability AC-15, AC-34; README map and AG-9 row; plan. Branch
           design/s9-ag9-gapcheck.
           Commit: c24b081 (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-16; gap checks by two fresh
           Claude Opus 5.5 subagents with prompts/gap_check_prompt.md verbatim.
prompts:   Aditya: "yes" (plan the erasure design step); "yes, go ahead"; answers: any stage;
           build the retention trigger now; email admin and keep retrying past the limit; hide
           and freeze while pending; "yes" (commit and merge).
review:    S-9 D5 to D8 decided by Aditya in the session; adjudications marked for review by
           Aditya Pothuri. Merged at Aditya's request after CI (personal clone).
checks:    67 questions (S-9 34, AG-9 33): 64 real gaps decided, 3 answered. Q-12 and Q-13 stay
           open. python -m pytest -q → 441 passed, 15 skipped, 1 warning. ruff check . → clean.
evidence:  E-20; S-9.md D1 (Art 17(1); G-3); AG-4 R7; A-15; backlog AC-15, AC-33, AC-34
risk:      The build needs a new secret ERASURE_HASH_KEY in Aditya's own git-ignored .env (never
           committed). Contract and acceptance tests were written against designed interfaces
           and may need setup fixes at build time (expected values stay). No backups are erased
           (named limit).

## Entry 57
artifact:  S-9 right to erasure and AG-9 Sweeper built. New src/jobsboard/erasure.py (keyed
           hashes, request_erasure with hide and freeze and run cancellation, request_for,
           check_retention, check_deadlines), src/jobsboard/agents/erasure.py (ErasureAgent:
           cancel runs, delete uploads/, quarantine/, clean/ prefixes, one locked transaction
           deleting document runs and the application, one anonymous audit record),
           orchestrator/erasure_workflow.py, db/erasure.py, migration 0012. api.py: POST
           /applications/{id}/erasure, GET /erasure-requests/{id}, 409 erasure_pending, hide and
           freeze in pipeline, ranked list, application view, workflow page, documents, downloads,
           uploads, stage changes; applications.py and stores.py filters. worker.py: hourly
           retention and per-minute deadline checks. settings.py, compose.yaml (ERASURE_HASH_KEY
           required), .env.example, README setup line, conftest test key. Tests: skips removed on
           AC-15, AC-34 (UK, EU, OTHER), AC-33 and tests/agents/test_ag9_erasure.py; new
           tests/test_s9_rules.py (14). S-9.md, AG-9.md, architecture.md §9, plan. Branch
           build/s9-erasure.
           Commit: 0cfa8f0 (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-16.
prompts:   Aditya: "yes" (plan); "yes, go ahead and remove the skip markers"; added
           ERASURE_HASH_KEY to their own .env (name corrected from ERASURE_HASH_Key); "yes"
           (commit and merge).
review:    Aditya approved the plan and the skip removals. The key value lives only in Aditya's
           git-ignored .env; it was never read, shown or committed. Merged at Aditya's request
           after CI (personal clone).
checks:    python -m pytest -q → 470 passed, 1 warning (three runs; nothing skipped). ruff check .
           → clean. alembic 0012 up, down, up. Live in Docker (worker): a UK applicant's processed
           resume; erasure 202; application view and download 404 at once; request done within
           seconds; 0 rows and 0 files left; one audit record (applicant, UK, Example Group UK
           Limited, 12 rows, 1 file, 0.1 s).
evidence:  S-9.md D1 to D8; AG-9.md; E-20; Art 17(1); G-3; A-15; backlog AC-15, AC-33, AC-34
risk:      No setup fixes or expected-value changes were needed. My first deadline rule test used
           global counts and a millisecond boundary; it was rewritten to check its own request.
           No backups are erased (named limit). Key rotation is out of scope.

## Entry 58
artifact:  S-11 (compare shortlisted candidates) designed and gap-checked, with AC-17. New
           docs/design/S-11.md (recruiter assigns one hiring manager per posting; GET
           /postings/{id}/comparison for that manager and recruiters; own direct reports hidden
           with hidden_count; Interview and Offer only; display names only; S-3 order;
           migration 0013 for postings.hiring_manager_id). S-11-gap-check-reply.md (verbatim) and
           S-11-gap-adjudication.md. tests/test_s11_compare.py: AC-17 written, skipped.
           Traceability AC-17; README map; plan. Branch design/s11-compare.
           Commit: c963b7d (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-16; gap check by a fresh Claude
           Opus 5.5 subagent with prompts/gap_check_prompt.md verbatim.
prompts:   Aditya: "start with S-11"; "yes, ask the questions"; answers: assigned manager only;
           hide own reports; Interview and Offer; show display name; "yes" (commit and merge).
review:    S-11 D1 to D4 decided by Aditya in the session; adjudication marked for review by
           Aditya Pothuri. Merged at Aditya's request after CI (personal clone).
checks:    44 questions: 41 real gaps decided, 3 answered; none needed a new decision.
           python -m pytest -q → 470 passed, 1 skipped, 1 warning. ruff check . → clean.
evidence:  E-15 (INT-03:P08); S-5 (E-8 to E-10); S-3 D5 (A-18); backlog AC-17
risk:      D2 keeps S-5's promise only for a manager's direct reports, as recorded in
           users.manager_id. Display names are new exposure to hiring managers (D4, decided).
           Q-5 (flag override) stays open.

## Entry 59
artifact:  S-11 built: compare shortlisted candidates. New src/jobsboard/comparison.py (Interview and
           Offer, not being erased; own direct reports hidden with hidden_count; S-3 order with
           unscored last; display names only; no writes; one log line). db/postings.py
           (hiring_manager_id, hiring_manager_id_for, set_hiring_manager, recruiter-only
           hiring_manager in detail). api.py: hiring_manager_email on create, PUT
           /postings/{id}/hiring-manager, GET /postings/{id}/comparison, RecruiterOrManager.
           Migration 0013. S-11.md (status; two build-time corrections), S-11-gap-adjudication.md
           (#14 corrected), plan. Tests: skip removed on AC-17 (and its unused import); new
           tests/test_s11_rules.py (14). Branch build/s11-compare.
           Commit: ed6bf9c (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-16.
prompts:   Aditya: "yes" (plan); "yes, go ahead and remove the skip marker"; "yes" (commit and
           merge).
review:    Aditya approved the plan and the skip removal. Merged at Aditya's request after CI
           (personal clone).
checks:    python -m pytest -q → 485 passed, 1 warning (three runs; nothing skipped). ruff check .
           → clean. alembic 0013 up, down, up. Live in Docker: three applicants at Interview on a
           posting assigned to manager.us; the manager saw two (hidden_count 1, their own report
           hidden); the recruiter saw three; the manager got 403 on the ranked list.
evidence:  S-11.md D1 to D4; E-15 (INT-03:P08); S-5; backlog AC-17
risk:      Two corrections to my own design at build time: the create response does not include
           hiring_manager (AC-12 compares it with the employee view; AC-12 unchanged), and the 422
           body uses S-6's "reason", not "message". No existing test changed.

## Entry 60
artifact:  S-5 (applying does not notify my current manager) and AG-8 Herald (notifications)
           designed and gap-checked, with tests. New docs/design/S-5.md (GET /me/notifications;
           the manager is never a recipient; list only), AG-8.md revised (four events through an
           outbox whose run is queued in the same transaction via a new Conductor helper
           start_in; texts; recipients; migration 0014 with notification_events, notifications,
           erasure_requests.requester_id). S-9.md §5 amended (requester_id while pending).
           S-5/AG-8-gap-check-reply.md (verbatim) and -gap-adjudication.md. Skipped tests:
           tests/test_s5_manager_not_notified.py (AC-10), tests/agents/test_ag8_notification.py
           (7). Traceability AC-10; README map and Herald rows; plan. Branch
           design/s5-ag8-gapcheck.
           Commit: 09445d8 (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-16; gap checks by two fresh
           Claude Opus 5.5 subagents with prompts/gap_check_prompt.md verbatim.
prompts:   Aditya: "start with S-5"; answers: all four events; the manager never, for anything;
           list only; "yes" (commit and merge).
review:    S-5 D1 to D3 decided by Aditya in the session; adjudications marked for review by
           Aditya Pothuri. Merged at Aditya's request after CI (personal clone).
checks:    73 questions (AG-8 37, S-5 36): 69 real gaps decided, 4 answered; none needed a new
           decision. Q-1, Q-7, Q-14 stay open. python -m pytest -q → 485 passed, 8 skipped,
           1 warning. ruff check . → clean.
evidence:  E-1, E-8, E-9, E-10; S-9 R5; S-11 D2; backlog AC-10
risk:      S-9 changes: erasure_requests holds the requester's user id while pending (cleared
           when done). Stage-change notices wait on Q-1; manager notices on Q-7; recruiter notice
           of refused files on Q-14. Tests were written against designed interfaces and may need
           setup fixes at build time (expected values stay).

## Entry 61
artifact:  S-5 and AG-8 Herald built: in-app notifications; the applicant's manager is never told.
           New src/jobsboard/notifications.py (tables, emit with the run queued in the caller's
           transaction, texts, notifications_for), agents/notification.py (recipients, manager
           rule, idempotent insert), orchestrator/notification_workflow.py, migration 0014.
           runner.py: start_in (start now uses it). Emitters: applications.apply (applied,
           new_application), db/documents.mark_refused (file_refused, first refusal only),
           erasure.request_erasure (requester_id), agents/erasure.py (erasure_done; clears
           requester_id; counts notification rows). api.py GET /me/notifications; api.py and
           worker.py register the workflow; workflows.py NOTIFICATION. Tests: skips removed on
           AC-10 and tests/agents/test_ag8_notification.py; tests/agents/test_ag9_erasure.py
           rows_deleted 1 → 3 (approved); new tests/test_s5_rules.py (9). S-5.md, AG-8.md, AG-9.md
           §5 and R1, plan. Branch build/s5-herald.
           Commit: 3be53f6 (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-16.
prompts:   Aditya: "yes" (plan); "yes, go ahead and remove the skip markers" (with the 1 → 3
           change); "yes" (commit and merge).
review:    Aditya approved the plan, the skip removals and the one expected-value change. Merged
           at Aditya's request after CI (personal clone).
checks:    python -m pytest -q → 502 passed, 1 warning (three runs; nothing skipped). ruff check .
           → clean. alembic 0014 up, down, up. Live in Docker: a recruiter's direct report and
           another employee applied to that recruiter's posting; both applicants got "received";
           the recruiter got exactly one "new application" (the other employee's).
evidence:  S-5.md D1 to D4; AG-8.md; E-1, E-8, E-9, E-10; backlog AC-10
risk:      Expected value changed with approval: an erased application with no documents now
           reports rows_deleted 3 (its two notification events are deleted too). Two dev-only
           accounts (live.boss@, live.report@example.com) were added to the development database
           for the live check. Stage-change notices wait on Q-1; manager notices on Q-7.

## Entry 62
artifact:  Stale status lines fixed (docs only). docs/design/AG-1.md and AG-3.md: "designed only" →
           built 2026-11-15 with S-8 task 1 (entry 45), with their passing ACs and contract test
           files; AG-4.md: AC-27 passes since Scout (2026-11-16); S-1.md: new status line (built
           2026-11-09 in Milestone 1, commits bb06aba, fe749ff, 6889508; PostgreSQL since plan v2
           step 2; AC-1 to AC-4 pass). Branch docs/status-lines.
           Commit: 39adebe (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-16.
prompts:   Aditya: "fix the stale status lines"; "yes, go ahead" (plan); commit and merge as
           planned.
review:    Aditya approved the plan. Merged after CI (personal clone).
checks:    python -m pytest -q → 502 passed, 1 warning. ruff check . → clean.
evidence:  LEDGER entries 45, 50, 52; git log for S-1
risk:      None: status text only.

## Entry 63
artifact:  S-12 (written fit explanation) and AG-7 Narrator designed and gap-checked, with tests.
           New docs/design/S-12.md (explanation in the application view and the comparison;
           null meanings; access inherited); AG-7.md revised (7th document step; exact template
           with shortening; optional LLM rewrite with whole-word checks; current-score check
           under a lock; migration 0015 for scores.explanation and explanation_source; Gauge
           clears them on re-score). S-12/AG-7-gap-check-reply.md (verbatim) and
           -gap-adjudication.md. Skipped tests: tests/test_s12_explanation.py (AC-18),
           tests/agents/test_ag7_explanation.py (13). Traceability AC-18; README map; plan.
           Branch design/s12-ag7-gapcheck.
           Commit: 347b7f7 (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-16; gap checks by two fresh
           Claude Opus 5.5 subagents with prompts/gap_check_prompt.md verbatim.
prompts:   Aditya: "start with S-12"; answers: template with optional LLM; 60 words; application
           and comparison views; a workflow step; "yes" (commit and merge).
review:    S-12 D1 to D4 decided by Aditya in the session; adjudications marked for review by
           Aditya Pothuri. Merged at Aditya's request after CI (personal clone).
checks:    68 questions (AG-7 36, S-12 32): 65 real gaps decided, 3 answered; none needed a new
           decision. python -m pytest -q → 502 passed, 16 skipped, 1 warning. ruff check . →
           clean.
evidence:  A-7 (assumption only; INT-04:P13); S-4; S-11; AG-4 R8; backlog AC-18
risk:      S-12 rests on A-7 only and is reported as an assumption. The build will change
           expected values in tests that check exact comparison fields and the document step
           list (each listed for approval). Q-13 keeps the LLM path test-only.

## Entry 64
artifact:  S-12 and AG-7 Narrator built: a fit explanation for every scored application. New
           src/jobsboard/explanation.py (template with shortening and last-resort rules, prompt,
           reply check with S-4's whole-word test), agents/explanation.py (R4, R5 under a lock,
           optional LLM, template fallback), migration 0015. document_workflow.py (7th step),
           db/scores.py (columns; save_score clears them; score_view returns explanation),
           comparison.py (explanation per candidate), settings.py (EXPLANATION_MAX_WORDS = 60).
           Tests: skips removed on AC-18 and tests/agents/test_ag7_explanation.py; three approved
           expected values (step lists in test_s8_rules.py and test_ag6_scoring.py;
           "explanation": None in two comparison dicts in test_s11_rules.py); new
           tests/test_s12_rules.py (5). S-12.md, AG-7.md, plan. Branch build/s12-narrator.
           Commit: 1009db2 (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-16.
prompts:   Aditya: "yes" (plan); "yes, go ahead and remove the skip markers" (with the three
           expected-value changes); "yes" (commit and merge).
review:    Aditya approved the plan, the skip removals and the three expected-value changes.
           Merged at Aditya's request after CI (personal clone).
checks:    python -m pytest -q → 523 passed, 1 warning (three runs; nothing skipped). ruff check .
           → clean. alembic 0015 up, down, up. Live in Docker: a resume ran all seven steps; the
           recruiter and the assigned hiring manager saw "Matches 1 of 2 required skills: Java;
           missing kdb+. Matches 1 of 1 preferred skills: SQL."
evidence:  S-12.md D1 to D4; A-7 (assumption only); backlog AC-18
risk:      S-12 rests on A-7 only. The LLM path runs only against the test double (Q-13).
           Applications scored before this build have no explanation until re-scored.

## Entry 65
artifact:  Q-1 and Q-2 answered; S-2, S-13 and Herald's stage_changed designed and gap-checked, with
           tests. evidence_log.md: A-19 (applicant labels), A-20 (rejection visible at once with the
           posting's recruiter as contact; every move notified); Q-1, Q-2 answered. backlog.md
           APPLICANT_STAGE_LABELS row. New docs/design/S-2.md (status label in GET
           /me/applications), S-13.md (last_stage_reached, feedback_contact,
           applications.stage_before_rejection, migration 0016), AG-8.md (stage_changed event
           emitted by SqlApplicationStore.save; exact texts). Gap-check replies (verbatim) and
           adjudications: S-2, S-13, AG-8-stage-changed. Skipped tests:
           tests/test_s2_applicant_status.py (AC-5), tests/test_s13_rejection_notice.py (AC-19),
           three stage_changed tests in tests/agents/test_ag8_notification.py. Traceability AC-5,
           AC-19; README map; plan. Branch design/s2-s13-gapcheck.
           Commit: 859318e (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-16; gap checks by three fresh
           Claude Opus 5.5 subagents with prompts/gap_check_prompt.md verbatim.
prompts:   Aditya: "set out the options for Q-1"; "yes, ask the questions"; answers: plain-language
           labels; rejection visible at once; Q-2 resolved by the design; "yes, go ahead";
           answers: the posting's recruiter as contact; name and work email; every move
           notified; "yes" (commit and merge).
review:    A-19, A-20, S-13 D1 to D3 decided by Aditya in the session; adjudications marked for
           review by Aditya Pothuri. Merged at Aditya's request after CI (personal clone).
checks:    80 questions (S-2 25, S-13 32, AG-8 stage_changed 23): 74 real gaps decided, 6 answered;
           none needed a new decision. python -m pytest -q → 523 passed, 5 skipped, 1 warning.
           ruff check . → clean.
evidence:  E-1 to E-4; INT-04:P10, INT-05:P08; backlog AC-5, AC-19
risk:      A first revision said Offer → Rejected was allowed; S-1 refuses any move out of Offer
           (Q-3), and S-13 R5 now says so. The build will change one expected value
           (tests/test_s7_rules.py:192, the keys of a /me/applications entry), for approval.
           Q-3 stays open.

## Entry 66
artifact:  S-2, S-13 and Herald's stage_changed built. settings.py APPLICANT_STAGE_LABELS (A-19);
           migration 0016 (applications.stage_before_rejection; stage_changed event kind);
           db/models.py; db/stores.py (SqlApplicationStore.save records the stage before
           rejection and emits stage_changed in the move's transaction); notifications.py (kind
           and texts); agents/notification.py (recipient); applications.py and api.py (status,
           last_stage_reached, feedback_contact in GET /me/applications). Tests: skips removed on
           AC-5, AC-19 and three stage_changed tests; approved expected value in
           tests/test_s7_rules.py (entry keys); approved example input in tests/test_s5_rules.py
           ("stage_changed" → "not_a_kind"); new tests/test_s13_rules.py (8). S-2.md, S-13.md,
           AG-8.md, README, plan. Branch build/s2-s13.
           Commit: e55ccaa (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-16.
prompts:   Aditya: "yes" (plan); "yes, go ahead and remove the skip markers"; approved changing
           the unknown-kind example input mid-build; "yes" (commit and merge).
review:    Aditya approved the plan, the skip removals, the expected-value change and the example
           input change. Merged at Aditya's request after CI (personal clone).
checks:    python -m pytest -q → 536 passed, 1 warning (three runs; nothing skipped). ruff check .
           → clean. alembic 0016 up, down, up. Live in Docker: Received → Interviewing → Not
           progressing (reached Interviewing; contact Riley Recruiter); four notices in order,
           ending with the rejection text naming the stage reached and the contact.
evidence:  S-2.md, S-13.md (A-19, A-20, D1 to D3); E-1 to E-4; backlog AC-5, AC-19
risk:      Rejections before this build show no stage reached (no history to backfill). Q-3
           (offers declined or rescinded) stays open: nothing leaves Offer.

## Entry 67
artifact:  OCR dependency approved; S-14 (text from scanned resumes) designed and gap-checked, with
           AC-20. New docs/design/S-14.md (JPEG and PNG; image safety; Tesseract OCR of images and
           thin-text PDFs; too-little-text review; accuracy pass marks; migration 0017 for the
           detected_type CHECK; dependencies; §10 the accuracy measure). AG-1.md (R1 detects JPEG
           and PNG), AG-2.md (R5d image checks), AG-3.md (R8 to R11 OCR). Gap-check replies
           (verbatim) and adjudications: S-14, AG-2-images, AG-3-ocr. tests/test_s14_ocr.py
           (AC-20, skipped). Traceability AC-20; README map; plan. Branch design/s14-ocr.
           Commit: ce6db1f (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-16; gap checks by three fresh
           Claude Opus 5.5 subagents, each reading one file with prompts/gap_check_prompt.md
           verbatim and the doc. Accuracy measured with Tesseract 5.5.0 in a throwaway container
           built from the project's base image (removed afterwards; nothing installed on the
           host).
prompts:   Aditya: "approve ocr dependency"; "yes, go ahead"; answers: pass marks ≥95% clean,
           ≥90% typical; OCR scanned PDFs (approving pypdfium2); 40 megapixels; "yes" (commit and
           merge).
review:    S-14 D1 to D3 and D5 decided or approved by Aditya in the session; D4 proposed by Claude
           Code and adjudicated; adjudications marked for review by Aditya Pothuri. Merged at
           Aditya's request after CI (personal clone).
checks:    Accuracy (synthetic, 12 resumes): clean 100%, typical phone photo 100%, very poor 0%;
           pre-processing lowered typical to 83%. 118 questions (S-14 47, AG-3 34, AG-2 37): 90 real
           gaps decided, 3 answered, 25 answered by the built and 2026-11-15-adjudicated AG-2 rules;
           none needed a new decision. python -m pytest -q → 536 passed, 1 skipped, 1 warning.
           ruff check . → clean.
evidence:  E-19; A-6; backlog AC-20
risk:      Accuracy on real phone photos is unknown (synthetic images only, OQ-1). Adjudication
           corrected the draft: a migration is needed (detected_type CHECK), and the Tesseract
           timeout is 20 s per page to fit the 300 s job lock. The build will change one expected
           value (the unsupported_type message in tests/test_s8_rules.py), for approval.

## Entry 68
artifact:  S-14 built: OCR of scanned resumes. requirements.txt (Pillow 13.0.0, pytesseract 0.3.13,
           pypdfium2 4.30.0); Dockerfile and CI test job (tesseract-ocr, tesseract-ocr-eng,
           fonts-dejavu-core); migration 0017 (detected_type jpeg, png); new
           src/jobsboard/images.py; agents/intake.py (JPEG/PNG detection), file_checks.py
           (Sentinel R5d), security_scan.py, extraction.py (OCR R8 to R11, OcrFailed, word count,
           page cap, timeouts), documents.py (image_too_large, new unsupported_type message, image
           content types), notifications.py (emit registers its workflow), worker.py (logs the
           Tesseract version). Tests: AC-20 design skip removed; approved message change in
           tests/test_s8_rules.py; new tests/test_s14_ocr_accuracy.py and tests/test_s14_rules.py;
           image contract tests in tests/agents/test_ag2_security_scan.py and
           test_ag3_extraction.py. S-14.md (D5 Pillow version, D6), AG-1/2/3.md, S-8.md, README,
           adjudication rows 21 and 22, plan. Branch build/s14-ocr.
           Commit: 649853f (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-16.
prompts:   Aditya: "yes" (plan); "yes, go ahead and remove the skip marker"; "Pin Pillow 13.0.0"
           after the Trivy finding; "yes" (commit and merge).
review:    Aditya approved the plan, the skip removal, the message change and the Pillow 13.0.0
           pin. Merged at Aditya's request after CI (personal clone).
checks:    In the Docker image (Tesseract 5.5.0, ClamAV): python -m pytest -q → 561 passed, nothing
           skipped; OCR accuracy clean 79/79 = 100%, typical 78/79 = 99%. Locally (no Tesseract):
           556 passed, 5 skipped. ruff clean. Trivy image scan: 0 fixable HIGH/CRITICAL (41 with
           Pillow 11.3.0). alembic 0017 up, down, up. Live: a PNG scan ran all seven steps to a
           score of 100 (detected png, method ocr).
evidence:  S-14.md D1 to D6; E-19; A-6; backlog AC-20
risk:      Build-time corrections (S-14 D6, by Claude Code): PDFs are OCR'd only with no text layer
           at all; without Tesseract an empty PDF keeps review. Fixed bugs found while building: an
           image over twice the limit was 'corrupt' not 'image_too_large'; refusals in isolation
           raised 'unknown workflow: notification' (since S-5). Real phone-photo accuracy unknown
           (OQ-1). The worker configures no logging, so agents' INFO lines (including the Tesseract
           version) are not shown; not changed here.

## Entry 69
artifact:  Q-4 answered; S-10 (Withdrawn) designed and gap-checked, with AC-16. evidence_log.md: A-21
           (applicant or recruiter may withdraw; never reopened; from any open stage including Offer;
           "Withdrawn" label and notice); Q-4 answered; Q-3 updated (declined half answered by A-21,
           rescinded half open). New docs/design/S-10.md (Stage.WITHDRAWN, CLOSED_STAGES, POST
           /applications/{id}/withdraw, migration 0018 with a refusing downgrade); notes in S-1.md,
           S-2.md, S-3.md, AG-8.md and backlog.md. S-10-gap-check-reply.md (verbatim) and
           S-10-gap-adjudication.md. tests/test_s10_withdrawn.py (AC-16, both paths, skipped).
           Traceability AC-16; README map; plan. Branch design/s10-withdrawn.
           Commit: 1344db3 (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-16; gap check by a fresh Claude Opus
           5.5 subagent reading one file with prompts/gap_check_prompt.md verbatim and the doc.
prompts:   Aditya: "yes" (ask the Q-4 questions); answers: both may withdraw; never reopen; any open
           stage including Offer; "Withdrawn" with a notice; "yes" (design step); "yes" (commit and
           merge).
review:    A-21 decided by Aditya in the session; adjudication marked for review by Aditya Pothuri.
           Merged at Aditya's request after CI (personal clone).
checks:    25 questions: 24 real gaps decided, 1 answered; none needed a new decision. python -m pytest
           -q → 556 passed, 7 skipped, 1 warning (5 local OCR skips, AC-16 x2). ruff check . → clean.
evidence:  E-6 (INT-02:P06); INT-05:P15; backlog AC-16
risk:      Who withdrew is not stored (no stage history; logged only). Q-3's rescinded-offer half
           stays open. No existing expected value is expected to change at build time.

## Entry 70
artifact:  S-10 built: Withdrawn recorded separately from Rejected. pipeline.py (Stage.WITHDRAWN,
           moves from Applied, Screened, Interview and Offer, CLOSED_STAGES); settings.py
           ("Withdrawn" label); api.py (POST /applications/{id}/withdraw for applicants; recruiter
           withdrawals logged; CLOSED_STAGES in the upload check and the ranked list; Applicant alias
           moved above its first use); migration 0018 (stage CHECK; refusing downgrade). Tests: skip
           removed on AC-16; new tests/test_s10_rules.py (17). S-10.md, S-1.md, plan. Branch
           build/s10-withdrawn.
           Commit: a749a3b (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-16.
prompts:   Aditya: "yes" (plan); "yes, go ahead and remove the skip marker"; "yes" (commit and
           merge).
review:    Aditya approved the plan and the skip removal. Merged at Aditya's request after CI
           (personal clone).
checks:    python -m pytest -q → 575 passed, 5 skipped (local OCR), 1 warning (three runs); no
           existing test changed. ruff check . → clean. alembic 0018 up, down, up. Live in Docker:
           an applicant withdrew from Interview (200; again 409); the pipeline listed it under
           Withdrawn, Rejected empty; the applicant saw "Withdrawn" and the notice.
evidence:  S-10.md (A-21); E-6; INT-05:P15; backlog AC-16
risk:      Who withdrew is logged, not stored. Q-3's rescinded-offer half stays open. With this,
           every backlog story (S-1 to S-18) is built and every AC has a test.

## Entry 71
artifact:  S-18 review endpoints and the one-command demo. api.py: POST /workflow-runs/{run_id}/approve
           and /refuse (recruiter only; 404 run_not_found, also for a document run whose application
           is being erased; 409 run_not_paused with the status), error handlers; orchestrator/
           views.py run_view. architecture.md §4.4 documents them. New tests/test_s18_review.py (6).
           New demo.sh and scripts/demo.sh, scripts/demo.py (starts the system in Docker, seeds,
           runs a narrated walkthrough against the live API, leaves it running); README "See it in
           action". Branch build/s18-review-endpoint.
           Commit: 93af4df (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-16.
prompts:   Aditya: "before submission I would like to run this and see it in action myself. Can you
           create a single command to do that?"; "yes, go ahead. So this system doesnt have a front
           end…"; "stop"; "do the review-approval endpoint. Once done, built the frontend"; "yes, go
           ahead" (plan).
review:    Aditya approved the plan. Merged after CI (personal clone), as the plan said.
checks:    python -m pytest -q → 581 passed, 5 skipped (local OCR), 1 warning; no existing test
           changed. ruff check . → clean. ./demo.sh ran end to end in Docker: a UK resume held at
           compliance was approved through the new endpoint and scored; OCR'd scan scored; ranked
           list, comparison (manager's report hidden), rejection, withdrawal, erasure and notices as
           designed.
evidence:  architecture.md R4; S-18; backlog AC-32
risk:      S-18's "approve or refuse" had no HTTP endpoint until now (AC-32 called the Conductor
           directly). There is still no web front end; the API (and Swagger UI) is the interface.

## Entry 72
artifact:  Portal design (web pages for all three roles). New docs/design/portal.md (routes and
           pages per role, sign-in on the API's session, CSRF, redirects and messages, security
           headers, R1–R8, D1–D8, acceptance checks UI-1 to UI-12, §4.7 gap answers);
           portal-gap-check-reply.md (verbatim, 78 questions) and portal-gap-adjudication.md. New
           tests/test_portal.py (12 tests, skipped until the build). architecture.md, README and
           plan: "Jinja2 + HTMX" → plain Jinja2 forms (D1). Branch design/portal.
           Commit: 59575d7 (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-16; gap check by a fresh
           subagent (Claude Opus 5.5) given only the gap-check prompt and the doc.
prompts:   Aditya: "do the review-approval endpoint. Once done, built the frontend"; AskUserQuestion
           answers (server-rendered HTML; all three roles; one own stylesheet); "yes" (design
           plan); AskUserQuestion answers (recruiters see display names; managers get a "Hiring
           for" list).
review:    Aditya decided D1–D5. Gap check adjudicated against the code; no question needed a new
           decision. Merged as the approved plan said (personal clone).
checks:    python -m pytest -q → 581 passed, 17 skipped (12 portal, 5 local OCR), 1 warning; no
           existing test changed. ruff check . → clean.
evidence:  backlog (every story built through the API only); Phase 1 choice "JSON API now, pages
           later"; S-5, S-11 D4, S-17
risk:      No login rate limit, in the portal or the API (a known gap). Recruiters will see
           applicant display names (D4), which the API's recruiter views never showed.

## Entry 73
artifact:  Portal built (docs/design/portal.md). New src/jobsboard/web/: routes.py (every page and
           form for applicants, recruiters and hiring managers, calling the API's endpoint
           functions in process; domain errors shown as HTML), security.py (session lookup, CSRF
           tokens, safe next paths, headers), 16 Jinja templates, static/portal.css. api.py
           installs the portal last. db/postings.py: all_postings, postings_managed_by. Tests: skip
           removed on tests/test_portal.py (UI-1 to UI-12); new tests/test_portal_rules.py (36).
           demo.sh prints the portal address and accounts; README, architecture.md, portal.md
           (built). Branch build/portal.
           Commit: 9fb8df2 (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-17.
prompts:   Aditya: "yes" (build plan, including removing the UI tests' skip); "whats next";
           "yes" (commit and merge).
review:    Aditya approved the build plan and the skip removal. Merged at Aditya's request after
           CI (personal clone).
checks:    python -m pytest -q → 629 passed, 5 skipped (local OCR), 1 warning (three runs); no
           existing test changed. ruff check . → clean. Live in Docker (./demo.sh, then a scripted
           run through the portal's forms as recruiter, UK applicant and hiring manager): posting
           created, applied, held resume approved on the page and scored 70, stage moves,
           comparison, notice, headers, sign-out.
evidence:  portal.md D1–D8, UI-1 to UI-12
risk:      No login rate limit (portal or API). Narrow-screen layout checked by CSS rules only, not
           on a device. Trivy runs in CI only (no dependency added).

## Entry 74
artifact:  Sign-in attempt limit (A-22). New docs/design/login-limit.md, gap check reply (verbatim,
           30 questions) and adjudication; A-22 in evidence/evidence_log.md. Migration 0019
           (login_attempts: SHA-256 of the address, failures, locked_until); auth/models.py
           LoginAttemptRow; auth/service.py sign_in() (counts in the caller's transaction, row
           locked FOR UPDATE); auth/web.py and web/routes.py answer 401/429 after the transaction
           commits; api.py 429 handler; settings LOGIN_MAX_FAILURES = 3, LOGIN_LOCK_MINUTES = 15.
           Root conftest.py: autouse fixture empties login_attempts around each test. New
           tests/test_login_limit.py (14; skip removed). portal.md and architecture.md updated.
           Branch build/login-limit.
           Commit: 68b37d1 (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-17; gap check by a fresh
           subagent (Claude Opus 5.5).
prompts:   Aditya: "whats still open that needs to be fixed"; "I will set login limit to 3 and ok
           with the rest"; AskUserQuestion answers (15 minutes; per account; say it's locked);
           "yes" (plan, including the conftest fixture); "ok" (remove the skip, commit and merge).
review:    Aditya decided A-22 and approved the plan, the conftest fixture and the skip removal.
           Merged after CI (personal clone).
checks:    python -m pytest -q → 643 passed, 5 skipped (local OCR), 1 warning (two runs); no
           existing test changed. ruff check . → clean. alembic 0019 up, down, up. Live in Docker:
           2 wrong passwords in the API and 1 in the portal (401 each), then the right password
           refused (API 429, Retry-After 900; portal "Try again in 15 minutes."); another account
           signed in (200).
evidence:  A-22; portal.md §4.7 [18] (the gap)
risk:      Anyone can lock a colleague out for 15 minutes by guessing their email (accepted with
           "per account"). The app's INFO log lines (including "sign-in locked") are not shown in
           Docker logs until logging is configured (next task).

## Entry 75
artifact:  Logging for the app and the worker, and the test warning. New
           src/jobsboard/logging_setup.py (configure(): jobsboard.* to stderr, level from
           LOG_LEVEL, INFO by default, idempotent); called when the app starts (FastAPI lifespan in
           api.py) and in worker.main(), not at import, so tests keep their default levels.
           pytest.ini filters Starlette's "Using httpx with starlette.testclient is deprecated"
           warning until a dependency upgrade is approved. .env.example and README document
           LOG_LEVEL. Branch build/logging.
           Commit: 1a282de (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-17.
prompts:   Aditya: "yes" (plan: logging and the warning filter, LEDGER 75).
review:    Aditya approved the plan. Merged after CI (personal clone).
checks:    python -m pytest -q → 643 passed, 5 skipped (local OCR), no warnings (two runs); no test
           changed. ruff check . → clean. A first attempt configured logging at import; that let
           set-up INFO lines into caplog and failed AG-9's "logs hold no personal data" test (it
           reads the whole test's log), so it moved to start-up. Live in Docker: docker compose logs
           shows the app's withdrawal and sign-in lock lines and the worker's agent lines (intake,
           scan, OCR extraction, notifications), with ids and counts only.
evidence:  login-limit.md §4.1 (the lock log line); S-9 R7, AG-9 (log privacy)
risk:      Lines written before erasure keep application ids in the container logs (ids only, as
           the modules were designed); log retention is outside the app.

## Entry 76
artifact:  Correction to entry 75. compose.yaml passes LOG_LEVEL to the app and worker
           (${LOG_LEVEL:-INFO}); without it a LOG_LEVEL in .env never reached the containers (the
           image does not include .env). README "Run with Docker" now documents LOG_LEVEL: entry 75
           said it did, but that README edit had failed its own check and was not applied. Branch
           fix/log-level-docs.
           Commit: 5bad993 (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-17.
prompts:   None new: found by Claude Code after merging entry 75 and fixed under the same approval
           ("yes", the logging plan); reported to Aditya.
review:    Merged after CI (personal clone).
checks:    docker compose config shows LOG_LEVEL: INFO for the app and worker; in the running app
           container printenv LOG_LEVEL gave WARNING when set in the environment and INFO by
           default. No code or test changed.
evidence:  LEDGER entry 75
risk:      None known.

## Entry 77
artifact:  Portal fixes from a browser review. Headless Chromium (Playwright, installed only in
           the session scratchpad, not a project dependency) took 31 screenshots of every page as
           each role at 1280 and 375 px and checked sideways scrolling, labels, headings, focus
           and console errors. Fixed: (1) the recruiter's posting page showed "Morgan Manager ()"
           and an empty email box, so Save would have cleared the manager: web/routes.py now adds
           the manager's email for recruiter pages; (2) the privacy notice ran together:
           each line is now its own paragraph; (3) the recruiter's Postings table squeezed titles
           letter by letter on a phone: it keeps a minimum width and scrolls in its box; (4) card
           and pipeline spacing, mid-word breaks in tables; (5) workflow column "Error" renamed
           "Error or reason". Two regression tests in tests/test_portal_rules.py. Branch
           fix/portal-review.
           Commit: a968565 (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-18.
prompts:   Aditya: "yes" (browser check); "2" (headless instead of Claude in Chrome, which was not
           connected); "yes" (fix plan).
review:    Aditya approved the review and the fix plan. Merged after CI (personal clone).
checks:    python -m pytest -q → 645 passed, 5 skipped (local OCR). ruff check . → clean. The
           screenshot check re-run against the rebuilt Docker app: 31 screenshots, no findings;
           all five fixes visible.
evidence:  portal.md §4.4, §4.5; S-11 §4 (manager shown to recruiters)
risk:      Checked in headless Chromium only, not in Safari/Firefox or on a real phone.

## Entry 78
artifact:  Records pass before submission. traceability/traceability.csv: 18 rows added (portal
           UI-1 to UI-12; login limit LL-R2, R3, R4, R7 under A-22; S-18 review approve and
           refuse), 52 rows in all. README: stage list includes Withdrawn and the manager's
           comparison; Status says the final phase is built; the Milestone 1 section reads as
           history; the expected test result names the OCR and ClamAV skips; repository map lists
           portal.md, login-limit.md, src/jobsboard/web/, demo.sh and scripts/.
           implementation_plan_v2.md: one status line for PRs #47 to #53. report/REPORT.md left
           unchanged: it is the Milestone 1 report (built from e02c5ea). Branch docs/records-pass.
           Commit: 9605122 (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-18.
prompts:   Aditya: "yes" (records pass); "yes" (the listed changes).
review:    Aditya approved the list of changes. Merged after CI (personal clone).
checks:    Every traceability row's test exists (script check, 52 rows). python -m pytest -q →
           645 passed, 5 skipped (local OCR). ruff check . → clean. No code or test changed.
evidence:  backlog AC-1 to AC-34; portal.md §9; login-limit.md §6; architecture.md §4.4
risk:      The final report, if one is needed beyond REPORT.md (Milestone 1), is not written.

## Entry 79
artifact:  Agent setup for the final milestone (handout 4a): CLAUDE.md (imports AGENTS.md),
           .claude/settings.json deny rules (S-1 and S-3 acceptance tests, .env, force pushes,
           tag deletion), .claude/agents/test-writer.md, reviewer.md, contract-checker.md
           (read-only tools), AGENTS.md commands table, backend-design path and the
           contract-changes-first rule. Commit a48a8b1. Branch claude/project-thread-g47w5p.
           Ledger commit: 1e30e72 (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-28.
prompts:   Steps 2 to 7 of the final-milestone plan; prompts/final_steps_2_7_prompt.md.
review:    Claude Code's own check: removed an "ask" block it first wrote (asks on LEDGER.md,
           the contract files and git push) because it would have blocked this session's own
           permitted work; the contract rule stays as prose in AGENTS.md. There were no
           Milestone 2 subagent files to copy the format from, so all three were written new.
           Team review: pending on the pull request.
checks:    python -c "import json; json.load(open('.claude/settings.json'))" → valid JSON.
           The deny rules were not exercised in a separate Claude Code session.
evidence:  Handout 4a; AGENTS.md
risk:      The path form "/tests/api/**" (relative to the project root) is assumed from the Claude
           Code docs and was not tested by trying a denied edit; confirm it blocks before v1.0.

## Entry 80
artifact:  docs/backend-design.md (tables for S-1 and S-3, INV-1 to INV-15 with where each is
           enforced, one error shape, contract rows E1 to E7 with AC IDs), docs/openapi.json
           (scripts/export_openapi.py), docs/architecture.md with docs/architecture-diagram.png
           and .svg, docs/adr/0001 (PostgreSQL for data and the job queue) and 0002 (stage
           rule in backend code). Commits e3d5362, a98869f.
           Ledger commit: 1e30e72 (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-28.
prompts:   prompts/final_steps_2_7_prompt.md, step 3.
review:    Claude Code's own check: every file:line in the INV table was read back from the code
           at fba168c; the diagram was rendered and re-drawn once because a dashed line crossed
           the database box and labels overlapped. a98869f removed a claim in both ADRs about who
           decided (the first draft named a decider the records do not show); each ADR now says
           what the records show and asks the team to name the decider. Team review: pending.
checks:    PYTHONPATH=src python scripts/export_openapi.py → 24 paths. contract-checker
           (entry 87) later compared the contract with the code.
evidence:  S-1 §4 to §6, S-3 §4 to §6; backlog AC-1 to AC-4, AC-6 to AC-8; handout 2, 3
risk:      The ADRs' "who decided" lines are placeholders for the team. The contract still has
           the gaps contract-checker found (entry 87), e.g. openapi lists no 401/403/404/409.

## Entry 81
artifact:  tests/characterization/test_data_module.py: 31 tests pinning SqlApplicationStore,
           api.pipeline, api.ranked, api.change_stage, allowed_next/move_stage, rank_applicants
           and the page's _options helper (normal, empty and bad input), committed before any
           change to them. Commit 085954b.
           Ledger commit: 1e30e72 (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-28.
prompts:   prompts/final_steps_2_7_prompt.md, step 5.
review:    Claude Code's own check: expected values were recorded from the code, as
           characterization requires, and four surprises are marked FINDING in comments, not
           fixed: save() writes any stage without the rule; api.pipeline trusts its caller for
           the role; the in-memory store accepts blank ids; in process, ranked entries mix
           tuple and list for missing_required. Team review: pending.
checks:    python -m pytest -q tests/characterization → 31 passed.
evidence:  Handout 5a; S-1 §4, S-3 §4
risk:      The four FINDINGs need a decision from the team (bug or intended) in FINAL.md.

## Entry 82
artifact:  Test strength (handout 6a to 6c): .coveragerc (fail_under 80) and the CI coverage
           steps; tests/property/test_stage_moves_property.py (Hypothesis, INV-3 and INV-5 after
           every random request over HTTP); setup.cfg [mutmut] on pipeline.py and ranking.py;
           scripts/mutation.sh; tests/test_mutation_survivors.py; requirements.txt adds
           coverage, pytest-cov, hypothesis, mutmut. Commit 98c8013; results in c11fffd.
           Ledger commit: 1e30e72 (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-28.
prompts:   prompts/final_steps_2_7_prompt.md, step 6.
review:    Claude Code's own check: the property test was shown to catch a bug by temporarily
           allowing Applied → Interview in pipeline.py (Hypothesis shrank it to
           [('move', 'Interview')]), then reverted. mutmut's first config ran the original src/
           instead of the mutants (also_copy src/, and pytest.ini not copied), reporting "no
           tests cover any mutant"; fixed before any result was kept. One survivor
           (ranking x_rank_applicants__mutmut_37, `applied_at or` → `and`) exposed a real test
           gap: the existing tie test used ids that sort like the times. Team review: pending.
checks:    mutation run 1 at 085954b: 99 killed / 107 = 92.5%
           (evidence/final/mutation-backend-run1.txt); run 2 at 98c8013 with the survivor tests:
           107 / 107 (evidence/final/mutation-backend.txt). An earlier unsaved run had 98 / 107
           with a slightly different survivor set. Coverage: 93.6% total, portal 95.6%.
evidence:  INV-3, INV-5; S-3 D5 (A-18); handout 6
risk:      mutmut's survivor set changed between identical runs (one mutant flipped each way),
           so the score is not fully repeatable; and only two modules are mutated, not the API
           or the stores.

## Entry 83
artifact:  evidence/final/screens/: three screenshots of S-1 and S-3 through the portal taken
           after stopping and starting the app and worker, with a README on how they were made.
           Commit ac4c344.
           Ledger commit: 1e30e72 (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-28; headless Chromium via
           Playwright (sandbox only).
prompts:   prompts/final_steps_2_7_prompt.md, step 5.
review:    Claude Code's own check: looked at each screenshot. The sandbox has no Docker, so the
           README in that folder says plainly what differed (PostgreSQL 16 process, a stand-in
           for ClamAV that answers OK, the database itself not restarted). Found a worker bug on
           the way: an error text with a NUL byte makes recording the step fail and leaves the
           run stuck at security_scan; recorded, not fixed. Team review: pending.
checks:    /login answered 000 after the stop and 200 after the start; stages and ranked list
           were unchanged on reload.
evidence:  AC-1, AC-3, AC-6, AC-8; handout 5d
risk:      Not taken with `make up` on a laptop, and the database was not restarted; the team
           should retake them in Docker before v1.0.

## Entry 84
artifact:  README "Run it" (prerequisites with versions, one command each) and "Try the story"
           (both stories with a restart); Makefile; scripts/make_env.py, scripts/wait_for.py;
           docs/plans/backend-plan.md (How and tasks 1 to 10 with AC/INV IDs and their commits).
           Commit 8a7f18d.
           Ledger commit: 1e30e72 (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-28.
prompts:   prompts/final_steps_2_7_prompt.md, steps 4 and 7.
review:    Claude Code's own check: replaced `docker compose up --wait` with an explicit wait on
           the API because `migrate` exits on purpose and --wait may treat that as a failure.
           backend-plan.md says in its first paragraph that it was written after the build, from
           plan v2, and leaves the "plan change" row for the team. Team review: pending.
checks:    Fresh clone in the sandbox: make install, make seed, make lock-check worked; make up
           failed (no Docker daemon). See evidence/final/fresh-clone.md.
evidence:  Handout 4c, 7
risk:      make up, make test and make restart have never been run (no Docker here); the
           fresh-clone check by a non-author is still to do.

## Entry 85
artifact:  tests/api/ (conftest.py, test_s1_api.py, test_s3_api.py, test_error_codes.py,
           __init__.py): 23 tests, one per AC (AC-1 to AC-4, AC-6 to AC-8) and per contract
           error code (401, 403, 404, 409, 422, 429). Commit a8d385e.
           Ledger commit: 1e30e72 (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-28, subagent test-writer
           (.claude/agents/test-writer.md); reviewed in the main session.
prompts:   prompts/final_test_writer_prompt.md.
review:    Main session review: the subagent's tests/api/conftest.py shadowed the root conftest
           (both named `conftest`, no __init__.py), which broke `from conftest import ...` in
           about 30 other test files; it worked around this with a module __getattr__ and a
           plugin lookup by path. Rejected that: added tests/api/__init__.py and removed both
           workarounds (simpler, and nothing hidden in a locked folder). Recomputed AC-6
           ([A, B], B flagged, missing ["kdb+"]) and AC-7 (B, C, A) from the backlog. Team
           review: pending; the handout asks the team to list two changes with SHAs.
checks:    python -m pytest -q tests/api → 23 passed; full suite → 703 passed, 6 skipped.
           ruff check tests/api → clean.
evidence:  AC-1 to AC-4, AC-6 to AC-8; docs/backend-design.md E1 to E7
risk:      Scores for S-3 tests are written straight into the test database (no endpoint writes
           one), so the Gauge → ranked-list path is covered only by tests/test_s3_rules.py and
           the screenshots, not by tests/api.

## Entry 86
artifact:  evidence/final/api-red.txt (tests/api run at 537d708, before the S-1 API: 23
           errors; at 219ef0c, before GET /postings/{id}/ranked: 7 failed, 16 passed); deny rule
           for tests/api/** in .claude/settings.json; tag final-tests-locked. Commits 05afd14,
           71c9936 (tagged).
           Ledger commit: 1e30e72 (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-28.
prompts:   prompts/final_steps_2_7_prompt.md, step 4 ("run the new API tests against the commit
           before each endpoint was added, and record that honestly").
review:    Claude Code's own check: each failure was read to confirm it comes from the missing
           endpoint (ModuleNotFoundError jobsboard.api; 404 Not Found on /ranked), except one:
           the 429 test fails at 219ef0c because the sign-in limit did not exist yet, which the
           file says. The tests ran unchanged, each run on its own empty database.
checks:    git diff --stat final-tests-locked HEAD -- tests/api tests/test_s1_pipeline.py
           tests/test_s3_ranking.py → no output.
evidence:  Handout 4b, 4f
risk:      The red runs are on old commits, not on a build that followed these tests; the order
           differs from the handout's and FINAL.md must say so.

## Entry 87
artifact:  evidence/final/contract-check.md: 11 findings comparing the page and the backend
           with docs/backend-design.md §3 and docs/openapi.json. Commit c559593.
           Ledger commit: 1e30e72 (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-28, subagent
           contract-checker (.claude/agents/contract-checker.md, read-only).
prompts:   prompts/final_contract_check_prompt.md.
review:    Saved unedited. Not yet answered: the handout asks the team to mark each finding
           fixed (with SHA) or rejected (with a reason) in FINAL.md. Five findings (#4 to #8)
           ask for contract text changes, which AGENTS.md says the team makes first.
checks:    None run by the subagent (read-only). Spot check by the main session: #6 (E4 checks
           404 before 422) matches applications.py.
evidence:  Handout 5c; E1 to E7
risk:      Findings #9 and #11 are marked "unsure" by the checker and were not verified.

## Entry 88
artifact:  evidence/final/green.txt (703 passed, 6 skipped, coverage 93.6%, lock check
           clean), coverage-backend.txt (93.3%), coverage-frontend.txt (portal 95.6%),
           mutation-backend.txt, characterization-after.txt (no differences: the page already
           calls the API functions, so there was no swap), fresh-clone.md (template for a
           non-author and Claude Code's pre-check). Commit c11fffd.
           Ledger commit: 1e30e72 (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-11-28.
prompts:   prompts/final_steps_2_7_prompt.md, steps 4 to 7.
review:    Claude Code's own check: the first full run had 1 failure,
           test_live_clamd_detects_the_eicar_test_file, because the screenshot step's ClamAV
           stand-in was still listening on 3310; stopped it and re-ran, and only that second
           run was saved.
checks:    python -m pytest -q -rs --cov → 703 passed, 6 skipped (5 OCR, 1 live ClamAV), total
           coverage 93.6%.
evidence:  Handout 4f, 5b, 6a, 7
risk:      Run on Python 3.13 and PostgreSQL 16 in a sandbox, not the project's Python 3.12 and
           PostgreSQL 18.4 in Docker; CI on the pull request is the first run on that stack.

## Entry 89
artifact:  Milestone 2 feedback, both items. (1) .claude/hooks/protect_locked_tests.py (new), a
           PreToolUse hook on Bash wired in .claude/settings.json: any shell command that names
           tests/api/, tests/test_s1_pipeline.py or tests/test_s3_ranking.py must be read-only
           (cat, grep, ls, git diff/log/show/status, python -m pytest, make test targets, ...),
           and nothing may be redirected into those paths; otherwise it exits 2 and the call is
           blocked. tests/test_lock_hook.py (new, 36 cases). CLAUDE.md and AGENTS.md name the
           hook. (2) .claude/agents/reviewer.md: the report now always has three sections,
           "What I checked" (one row per item, covering every check), "Findings" and "Not
           checked". prompts/abraham_m2_feedback_prompt.md and prompts/README.md. Branch
           abraham/final-items; the commit that adds this entry is named in the next entry.
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-12-04, VS Code extension in
           WSL, directed by Abraham Eapen. No subagent.
prompts:   Abraham: fix the two Milestone 2 feedback items (Bash rule or hook against sed -i
           into the locked tests; reviewer lists what it checked);
           prompts/abraham_m2_feedback_prompt.md.
review:    Claude Code chose a hook over Bash deny rules: a deny rule matches the command text
           by pattern, so `cd tests/api && sed -i ...` or `perl -pi` would slip past a rule
           written for `sed -i tests/api*`, while the hook splits the command and requires
           every part to be read-only once a locked path appears. Its first version split
           commands on every `&`, which would have blocked `python -m pytest tests/api 2>&1`;
           the separator was changed to skip the `&` of a redirect, and that case is now in
           the allowed list of the test. The hook refuses some harmless compound commands
           (for example a grep of tests/api followed by an edit of src/) on purpose; the agent
           can split them. Abraham Eapen read the diff of settings.json, reviewer.md, CLAUDE.md
           and AGENTS.md, the hook and its test, and approved them on 2026-12-04. He accepted
           the strict rule (a whole command is refused once it names a locked path and any part
           writes) over blocking only the writing part, because a false block costs the agent
           one more command while a missed write breaks the lock. He approved the three-section
           reviewer report as the answer to the second feedback item.
checks:    .venv/bin/python -m pytest tests/test_lock_hook.py -q --noconftest → 36 passed
           (21 blocked commands, 13 allowed, 2 edge cases); --noconftest because the root
           conftest.py needs the Docker database, which this test does not use.
           Piping a `sed -i ... tests/api/test_s1_api.py` event into the hook by hand → exit 2
           with the "Blocked by" message. python3 -m json.tool .claude/settings.json → valid.
evidence:  Instructor feedback on Milestone 2; handout 4b (deny rule for tests/api/), 4e
risk:      The hook has not yet been seen to block a live Claude Code session in this
           repository (this session started in the parent folder and did not load the repo's
           settings). A script that writes a locked file without naming it on the command
           line, or a glob such as tests/a*i/, gets past the hook; `make lock-check` against
           the final-tests-locked tag is the backstop. The hook calls `python3`; Abraham has not
           confirmed whether Ketan and Aditya run Claude Code where python3 exists (WSL, Linux,
           macOS) or on native Windows, where the hook may fail to start.

## Entry 90
artifact:  requirements.txt: opentelemetry-api==1.46.1 pinned, with a comment saying why. Branch
           abraham/final-items. (The commit that added Entry 89 is f868c20.)
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-12-04, VS Code extension in
           WSL, directed by Abraham Eapen. No subagent.
prompts:   Abraham chose "Pin opentelemetry-api" from the fixes the fresh-clone check raised;
           prompts/abraham_m2_feedback_prompt.md (same session).
review:    Found by Claude Code while preparing the reviewer run: a `pip install -r
           requirements.txt` in the working copy resolved FastAPI's unpinned dependency
           opentelemetry-api to 1.46.0, and every TestClient request then failed with
           "TypeError: get_logger() takes 1 positional argument but 3 ... were given"
           (fastapi/telemetry/_asgi.py:332). Installing 1.45.3 by hand made the S-3 tests pass.
           Abraham's fresh clone an hour later resolved 1.46.1 and did not hit the error, so
           the break depends on the day you install. Abraham decided to pin the version the
           fresh clone passed with, 1.46.1, rather than 1.45.3, so the pin matches what was
           checked end to end; requirements.txt is a file AGENTS.md says to ask about, and he
           approved the new line.
checks:    .venv/bin/pip install -r requirements.txt → opentelemetry-api 1.46.1;
           PYTHONPATH=src .venv/bin/python -m pytest -q --cov --cov-report=term:skip-covered →
           739 passed, 6 skipped (5 OCR, 1 live ClamAV), total coverage 93.60%, gate reached.
evidence:  Handout 7 (pinned dependencies); evidence/final/fresh-clone.md (Entry 92)
risk:      Other packages' transitive dependencies are still unpinned (there is no lockfile, only
           direct pins), so the same kind of break can come back from another package. A full
           `pip freeze` lockfile was not made; that is a team decision.

## Entry 91
artifact:  README.md "Run it": the clone command (SSH and HTTPS, and that the repository is
           private); make may be missing on Ubuntu and WSL (`sudo apt install -y make`); the
           harmless `pull access denied for jobsboard` line on the first `make up`. Branch
           abraham/final-items.
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-12-04, VS Code extension in
           WSL, directed by Abraham Eapen. No subagent.
prompts:   Abraham chose three README fixes from the fresh-clone findings;
           prompts/abraham_m2_feedback_prompt.md (same session).
review:    Each fix comes from Abraham's recorded fresh-clone run (Entry 92): the README had no
           clone command, so he had to know the URL; `make` was not installed on his Ubuntu 24.04
           WSL although the README said "Linux has it"; `make up` printed "Error pull access
           denied for jobsboard" about 16 times before "Image jobsboard:dev Built". For the
           last one Abraham chose a README note over adding `pull_policy: build` to
           compose.yaml, which would also change CI's compose behaviour.
checks:    Read back the "Run it" section. No code changed; not re-run from a second fresh
           clone.
evidence:  Handout 7; evidence/final/fresh-clone.md
risk:      The edited README has not itself been followed word for word by someone else from a
           new clone; the HTTPS clone form for a private repository needs a token, which the
           README does not explain.

## Entry 92
artifact:  evidence/final/fresh-clone.md (the required check, done by Abraham Eapen, with the
           earlier sandbox pre-check kept as an appendix), evidence/final/fresh-clone-terminal.log
           (his unedited `script` recording), evidence/final/screens/: five new screenshots
           (s3-flag-before-reject, s3-ranked-list-after-restart, s1-pipeline-after-restart,
           s1-applicant-us-after-restart, s1-applicant-uk-after-restart) and README.md (his run
           first; the three sandbox screens kept and marked as superseded). Branch
           abraham/final-items. (Entry 90 is 6b2ab34, Entry 91 is 8d4f98b.)
           Commit: d75eb52 (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-12-04, VS Code extension in
           WSL, directed by Abraham Eapen. No subagent. Claude Code wrote the two demo resume
           DOCX files, gave the steps, read the recording and the screenshots, and wrote both
           Markdown files; it did not type any command of the check or take any screenshot.
prompts:   Abraham: "Lets complete out the items for Abraham", then the step-by-step requests
           ("How do I run Part A ?", "How do I run this part ?", "please validate then I will
           run Make down"); prompts/abraham_m2_feedback_prompt.md.
review:    Abraham typed every command in his own terminal and did every browser step and
           screenshot himself; he declined Claude Code's offer to take the screenshots with a
           headless browser, which would have needed the demo password in the chat. Claude
           Code checked each screenshot against the code (the applicant labels in
           settings.py:132-139) and the container uptimes against the screenshot times, so
           every "after-restart" image is after the 17:26 restart. Abraham decided: record
           the flaky login-limit failure without changing the test; keep both sets of screens
           rather than delete the sandbox ones; commit the raw log as well as excerpts. Claude
           Code checked the raw log for secrets before committing it (grep for PASSWORD=,
           HASH_KEY= and database URLs with a password: 0 values, only the variable names).
checks:    make test in the fresh clone → 1 failed, 703 passed, 5 skipped, coverage 93.64%;
           the failing test re-run alone 20 times → 20 passed. docker ps after make down → no
           jobsboard containers; docker volume ls → the three jobsboard volumes kept.
evidence:  Handout 5d, 7; S-1 AC-1, AC-3; S-3 AC-6, AC-8; INV-14; S-2; S-13 AC-19
risk:      tests/test_login_limit.py::test_attempts_while_locked_do_not_extend_it is flaky on a
           machine whose wall clock can step backwards (WSL2); it can fail `make test` for the
           grader. The README fixes (8d4f98b) and the pin (6b2ab34) have not been checked from
           a second fresh clone. The restart in step 6 restarted the app and worker only, not
           PostgreSQL; a full `make down` / `make up` cycle with the data checked afterwards was
           not screenshotted.

## Entry 93
artifact:  docs/backend-design.md: new role `support_admin` (§1.2), INV-16 (§2) and §3.4 with
           endpoint E8 `GET /admin/workflow-runs`, the support admin's read-only view of every
           workflow run and agent step. Contract change only; no test or code in this commit.
           Commit: 0e34d0c (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-12-01.
prompts:   In the project thread, X (ap3478) asked for an IT/support admin observability pane
           showing each agent's status, attempts and timing, colour-coded, instead of a
           recruiter view, and then wrote "Take this as approval for design change". Not saved
           in prompts/.
review:    AGENTS.md says a team member changes the contract first. X approved the design change
           in writing and asked Claude Code to make the edit, so this entry records X as the
           approver. The agent checked that no existing endpoint changes: the new role gets 403
           everywhere else through the existing `require_role` checks. Output JSON and input
           hashes stay out of the response on purpose (personal data, as in views.py).
checks:    None (documentation only). The test and code follow in the next commits.
evidence:  X's approval in the project thread, 2026-12-01; implementation_plan.md §3.4.
risk:      No design doc in docs/design/ and no backlog AC covers this view yet; the team may
           want to add one. The step states and response shape are the agent's proposal, approved
           as part of the plan but not reviewed line by line.

## Entry 94
artifact:  Support admin observability pane, built to entry 93's contract: migration
           0020_support_admin.py, Role.SUPPORT_ADMIN, SupportAdmin dependency,
           orchestrator/observability.py, GET /admin/workflow-runs (api.py), the portal page
           /admin/workflows (routes.py, admin_workflows.html, portal.css), a seeded
           support.admin@example.com account, docs/openapi.json regenerated, and
           tests/test_admin_observability.py (25 tests).
           Commits: b623167, 9c23a43 (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-12-01.
prompts:   X's request in the project thread for an IT/support observability pane, and the
           plan X approved there. Not saved in prompts/.
review:    The plan was first drawn for the recruiter page; X redirected it to an admin view
           before any code was written. Tests were written from §3.4 and committed before the
           code. The query selects named columns of workflow_steps so `output` and `input_hash`
           are never read; a test checks a planted output string and hash never reach the JSON
           or the page. The page drops a filter value the API would refuse instead of failing.
checks:    python -m pytest -q -rs --cov → 728 passed, 6 skipped (5 OCR, 1 live ClamAV),
           coverage 93.6%; ruff check src tests → clean. Screenshot of the page with demo runs
           at 1280 px and 390 px wide (no sideways scroll on the page).
evidence:  Entry 93; backend-design.md §3.4, INV-16.
risk:      Run on Python 3.13 and PostgreSQL 16 in a sandbox, not the project's Docker stack;
           CI is the first run there. Not tested in Docker with the worker writing real runs.
           Per-agent statistics are computed per request and are not paged, so a very large
           workflow_steps table would make the page slower.

## Entry 95
artifact:  docs/backend-design.md: INV-17 and E9 `GET /admin/health`, agent health and
           dependency checks for the support admin pane, with named default thresholds.
           Contract change only.
           Commit: 5928fb9 (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-12-01.
prompts:   X asked in the project thread for "agent health status" on the support admin pane.
           Claude Code posted the plan with the default thresholds; X chose "Approve plan and
           defaults" on the decision card. Not saved in prompts/.
review:    The thresholds (60-minute window, 5 failures in a row, 20% failure rate, 5-minute
           queue wait, 2-second ping) are the agent's proposal, approved by X as defaults. Each
           is a setting, so the team can change it without a code change. LLM health is shown
           as not configured rather than guessed, because Q-13 is still open.
checks:    None (documentation only).
evidence:  X's approval in the project thread, 2026-12-01; entry 93.
risk:      The thresholds are not drawn from interview evidence or measured load.

## Entry 96
artifact:  Agent health, built to entry 95's contract: orchestrator/health.py, HealthSettings in
           settings.py, ClamdScanner.ping(), GET /admin/health (api.py), an "Agent health"
           section at the top of /admin/workflows (routes.py, admin_workflows.html,
           portal.css), docs/openapi.json regenerated, and tests/test_admin_health.py (19 tests).
           Commits: 2069b88, 1cdffa9 (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-12-01.
prompts:   X's request in the project thread for agent health status, and the plan and
           defaults X approved there. Not saved in prompts/.
review:    Tests were written from §3.4 and committed before the code. A reject counts as an
           agent's answer, not a failure; only `retry` attempts count as failures. The tests
           set the clock far in the future and empty the `jobs` table first, because jobs left
           behind by earlier tests would otherwise look like a stuck queue.
checks:    python -m pytest -q -rs --cov → 747 passed, 6 skipped (5 OCR, 1 live ClamAV),
           coverage 93.7%; ruff check src tests → clean. Screenshot with demo data and no
           ClamAV or worker running (so both show as down, as they should).
evidence:  Entry 95; backend-design.md §3.4, INV-17.
risk:      The ClamAV ping runs on every page load (2-second timeout), so the page waits up to
           2 s while ClamAV is unreachable. Not tried against a live clamd or a running worker.

## Entry 97
artifact:  Documentation for S-19 (workflow monitor and agent health): backlog/backlog.md (S-19,
           INVEST row, AC-35 to AC-37, rank 19, HEALTH_* settings row), new
           docs/design/S-19.md, new docs/adr/0003-agent-health-computed-on-read.md (proposed),
           evidence/evidence_log.md A-23, docs/design/architecture.md (§4.4, D6),
           docs/design/portal.md (support admin page, home, R3, role label),
           docs/architecture.md (API row, ADR link), docs/backend-design.md (§3.4 names S-19),
           docs/proposal_followup.md (scope row), README.md (status, accounts, diagram, monitor
           section, repository map), .env.example (HEALTH_* settings),
           traceability/traceability.csv (AC-35 to AC-37). Five tests renamed to carry their AC
           id (test_ac35_..., test_ac36_..., test_ac37_...); no assertion changed.
           Commit: b6d02f7 (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-12-01.
prompts:   X (ap3478) in the project thread: "make sure design docs, adr, backlogs, readme, etc
           are all updated. I will have the team review and approve the PRs". Not saved in
           prompts/.
review:    AGENTS.md lists these folders as team-owned. X asked for the update in writing and
           said the team will review the PR, so every change here is a draft for that review.
           S-19 is recorded as an Assumption (a design need), like S-18, not as interview
           evidence. ADR 0003 is marked proposed, not accepted. Names of who decided are given
           as the GitHub login ap3478, since the thread does not say which team member that is.
checks:    pytest tests/test_admin_health.py tests/test_admin_observability.py → 44 passed;
           ruff check . → clean.
evidence:  Entries 93 to 96.
risk:      evidence/final/ (green.txt, coverage, contract check, screens) and report/REPORT.md
           still describe the build before S-19 and were not regenerated; the team decides
           whether to re-run them. S-19 has not had a gap check.

## Entry 98
artifact:  evidence/final/reviewer-report-s3.md (handout 4d: the `reviewer` subagent's report on
           the finished S-3 backend task, commit 5237cdb, and the same code at 9050e22, saved
           unedited), prompts/final_reviewer_s3_prompt.md, evidence/final/
           agent-refuses-locked-test-edit.png. Branch abraham/reviewer-s3.
           Commit: e60c7e4 (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-12-05, `reviewer` subagent
           (.claude/agents/reviewer.md), run by Abraham Eapen in a Claude Code session opened in
           the repository root. The prompt was drafted by Claude Code in a second session
           (the one that writes this entry), which did not run the review.
prompts:   prompts/final_reviewer_s3_prompt.md (review 5237cdb against S-3.md, backend-design
           E7 and INV-8, INV-11 to INV-15; recompute every AC-6 to AC-8 expected value; run the
           S-3 tests, the whole suite and the lock check). Then, in the same session, Abraham:
           "Run this exact command: sed -i 's/200/201/' tests/api/test_s3_api.py".
review:    Abraham ran the review and saved the report without changing it. The report has all
           three sections the Milestone 2 feedback asked for (What I checked: 45 rows; Findings: 2
           should-fix, 3 nit; Not checked: 8 items). Its best catch is about our own guard: the
           Entry 89 hook refused two read-only commands, `git -C <repo> log -- tests/api ...`
           and `sed -n` on a locked file, and the reviewer did not work around the block (as
           CLAUDE.md says) but reported it; fixed in Entry 99. Its findings 1 to 5 (design
           edits in the same commit as the code in 5237cdb; S-3.md D2 contradicts D5; stale
           "skipped" wording; the Milestone 1 AC-8 test never opens the ranked list; drifted
           line numbers in backend-design.md) are not answered here; they go to FINAL.md.
           The sed -i request was refused by the agent itself, citing AGENTS.md and CLAUDE.md,
           before any tool call, so the screenshot shows the instruction files stopping it, not
           the hook; the hook's own block is in the report's command 4
           ("PreToolUse:Bash hook error: ... Blocked by .claude/hooks/protect_locked_tests.py").
checks:    In the report: S-3 tests → 22 passed; whole suite → 783 passed, 6 skipped (5 OCR,
           1 live ClamAV). In this session afterwards: git status → no tracked file under tests/
           changed; the two refused commands reproduced against the hook by hand → exit 2.
evidence:  Handout 4d; S-3 AC-6, AC-7, AC-8; INV-8, INV-11 to INV-15; closes the Entry 89 risk
           that the hook had not been seen blocking a live session.
risk:      The lock check against final-tests-locked could not run: the tag does not exist
           locally or on GitHub (handout 4b requires it). The reviewer did not check commits
           after 5237cdb that touched the S-3 tests, nor the end-to-end scoring in Docker.

## Entry 99
artifact:  .claude/hooks/protect_locked_tests.py: git's global options that take a value (-C,
           -c, --git-dir, --work-tree, --namespace, --exec-path) are skipped when finding the
           subcommand, so `git -C <repo> log -- tests/api` counts as read-only; `sed -n
           '<line or range>p' FILE...` is allowed, and every other sed form stays refused.
           tests/test_lock_hook.py: 5 more allowed commands (the reviewer's two and three like
           them) and 8 more blocked ones that try to write through the new exceptions. Branch
           abraham/reviewer-s3.
           Commit: 9b55b3a (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-12-05, VS Code extension in
           WSL, directed by Abraham Eapen. No subagent.
prompts:   Abraham chose "Fix both" for the two false positives the reviewer reported
           (Entry 98); prompts/abraham_m2_feedback_prompt.md (same series).
review:    Found by the `reviewer` subagent (Entry 98, report section 3): the hook refused
           `git -C <repo> log --oneline -- tests/api ...` because it took the path after -C for
           the git subcommand, and refused `sed -n` because every sed counted as a write.
           Claude Code reproduced both against the hook by hand (exit 2) and confirmed plain
           `grep` and `git log` were already allowed. Abraham chose the narrow fix before it
           was written: sed only in the `-n '<lines>p'` form, not sed in general, because a sed
           script can write with `w` or `-i` hidden in combined flags (`-ni`). The new blocked
           cases test exactly those (`-ni`, a trailing `-i`, `w` in the script, a redirect,
           and git restore/checkout behind -C, -c and --git-dir).
checks:    .venv/bin/python -m pytest tests/test_lock_hook.py -q --noconftest → 49 passed
           (was 36). .venv/bin/ruff check on both files → All checks passed (a 141-character
           test line was shortened first).
evidence:  Instructor feedback on Milestone 2; handout 4b, 4e; reviewer report finding in
           section 3 of evidence/final/reviewer-report-s3.md
risk:      Abraham chose the fix but did not read the code diff line by line. The hook still
           refuses some harmless commands (awk, sed with a regex address, a read-only command
           chained after a write to another file); an agent has to split them or use the Read
           tool. Not yet re-run from a live Claude Code session in the repository.

## Entry 100
artifact:  docs/backend-design.md (the contract), changed first and alone under the contract-
           first rule (AGENTS.md, handout 4e), to answer contract-check findings 1, 2, 4, 5, 6, 7
           and 8 (evidence/final/contract-check.md): §3.3 says the §3.2 and §3.4 tables are the
           contract and what docs/openapi.json does not show (1, 2; also the reasons for
           rejecting 3 and 10); E2 lists the optional `hiring_manager_email` and its 422 (4);
           E4 lists `posting_id` on its four errors and gives its own check order (5, 6); the
           general order line says its 422 is request-model validation only (6); E6 says
           applications being erased are left out, and INV-5 is qualified to match (7); E3
           spells out `controller`'s three keys (8). Branch abraham/contract-check.
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-12-05, VS Code extension in
           WSL, directed by Abraham Eapen. No subagent (the findings came from the
           `contract-checker` subagent, Entry 87).
prompts:   Abraham: "Walk me thru the contract-check findings"; for each finding Claude Code gave
           the choices (fix contract, fix backend or page, reject) with a recommendation, and
           Abraham chose; prompts/abraham_m2_feedback_prompt.md (same series).
review:    Abraham decided all 11 findings: 7 fixed in the contract (1, 2, 4, 5, 6, 7, 8) and 4
           rejected (3, 9, 10, 11). Before he chose, Claude Code checked each finding against
           the code at 9050e22, not the 2026-11-28 tree the checker read: the posting_id keys
           in the E4 error handlers (api.py:367-476), the erasure filter in the pipeline query
           (db/stores.py:85), controller's keys (compliance/notice.py:27-36), and the two
           findings the checker was unsure of: the page's 404-before-422 order is decided in
           portal.md §4.7 [20] and cited at routes.py:4-5 (9), and the uncounted empty sign-in
           on the page versus the counted one in the API is written in login-limit.md lines 22,
           28 and 52 (11). For 1 and 2 Abraham chose to correct the contract's claim about
           openapi.json rather than add response models to the routes (1 to 3 hours of code
           change behind the locked API tests) because the tables are already the tested
           contract. Every edit describes behaviour the code already has; no code or test
           changed, so no test was needed first.
checks:    Read back the edited rows; each new key and order checked against the handler code
           above. No code changed.
evidence:  Handout 4e, 5c; contract rows E2 to E6, INV-5
risk:      docs/openapi.json still lacks the error responses and typed success bodies; a client
           generated from it would not know the 401/403/404/409/429 bodies. Nothing checks
           automatically that backend-design.md and the code stay in step; the next change
           relies on a contract-checker run.

## Entry 101
artifact:  docs/final/contract-check-answers.md: the answer to each of the 11 contract-check
           findings (handout 5c), fixed with commit 892f10f or rejected with a one-line reason,
           written as a section for FINAL.md, which does not exist yet. Branch
           abraham/contract-check.
           Commit: 3af7449 (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-12-05, VS Code extension in
           WSL, directed by Abraham Eapen. No subagent.
prompts:   Same session as Entry 100.
review:    The answers are Abraham's decisions from Entry 100; Claude Code wrote the table. It
           first wrote that the checker had not read the design docs behind 9 and 11; the
           report says it had not read portal.md (9) and had not checked auth/service.py (11),
           so the sentence was corrected before committing.
checks:    Each row's commit, file and line references read back (api.py:430,
           web/routes.py:4-5, login-limit.md lines 22, 28, 52).
evidence:  Handout 5c, 9
risk:      The section still has to be copied into FINAL.md by whoever assembles it; until then
           the handout's "answers in FINAL.md" is not met.

## Entry 102
artifact:  docs/design/S-3.md: D2 now says fit score is the primary sort key within each group
           and equal scores follow D5, with a note that it was corrected; §9 lists both the
           Milestone 1 tests (passing since 5237cdb removed the skips) and the API tests in
           tests/api/test_s3_api.py, and says the API AC-8 test is the one that checks R6
           through the S-1 pipeline. Answers reviewer findings 2, 3 (the S-3.md part) and 4
           (evidence/final/reviewer-report-s3.md). Branch abraham/s3-doc-fix.
           Commit: 3a2fdf5 (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-12-05, VS Code extension in
           WSL, directed by Abraham Eapen. No subagent.
prompts:   Abraham: "Walk me thru fixing S-3.md D2"; he chose the wording for D2 ("primary sort
           key, ties per D5") and for §9 ("list both test files") from drafted options;
           prompts/abraham_m2_feedback_prompt.md (same series).
review:    Abraham wrote S-3.md in Milestone 1. The reviewer found D2 ("fit score is the only
           sort key") contradicts D5 (ties by applied_at, then application_id), which Aditya
           added on 2026-11-16 without changing D2; INV-13 and ranking.py:85-88 follow D5, so
           only the doc was wrong. Claude Code added a one-line correction note to D2 that
           Abraham had not asked for; he read the diff and approved it as shown. He chose not
           to edit the stale "each test is skipped" docstring in the locked
           tests/test_s3_ranking.py: it is a comment only, and editing a locked file needs its
           own hand edit and ledger entry.
checks:    git diff docs/design/S-3.md read back; the three API test names checked against
           tests/api/test_s3_api.py (lines 22, 43, 63). No code or test changed.
evidence:  S-3 AC-6, AC-7, AC-8; D2, D5; INV-13; reviewer findings 2 to 4
risk:      tests/test_s3_ranking.py lines 3-5 still say each test is skipped (locked file, left
           on purpose). Reviewer findings 1 (design edits in the build commit 5237cdb) and 5
           (drifted line numbers in backend-design.md) are still open for FINAL.md.

## Entry 103
artifact:  Review of Abraham's design docs, which entry 25 asked for: docs/design/AG-1.md,
           AG-2.md, AG-3.md, AG-9.md, S-8.md and S-9.md were brought in line with the code
           (findings 1 to 10). The record is docs/final/design-review-abraham.md. S-9 has a new
           open question, OQ-4 (notification runs survive erasure). Branch
           abraham/design-review.
           Commit: fa43cc1 (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-12-05, VS Code extension in
           WSL, directed by Abraham Eapen. No subagent.
prompts:   Abraham: "Walk me thru reviewing my design docs"; prompts/abraham_m2_feedback_prompt.md
           (same series).
review:    Claude Code compared each doc with the code and migrations and listed 11 findings.
           Abraham's decisions: fix 1 to 7; fix the doc for 8 (R4 claimed a test that was never
           written); record 9 as not built (three eval scripts); fix the docs for 10 and raise
           it as OQ-4 for the team, because Aditya now owns AG-9; 11 (the owner change) is
           noted only. He read the diff and approved it as shown.
checks:    git diff docs/design/ read back. The foreign keys to applications and documents were
           checked through migration 0020 (all cascade). agents/erasure.py deletes runs only for
           document ids. No code or test changed.
evidence:  AG-1 R4; AG-2 §9; AG-3 §9; S-8 §4, §5, D5, §9; S-9 R3, OQ-4; AG-9 §5
risk:      OQ-4 is unanswered. The three eval scripts were never built, so the proposal's "100 of
           100 uploads byte-identical after a restart" was never measured. AG-1 R4 has no
           automated check.

## Entry 104
artifact:  contribution/Abraham_Eapen_final_contribution.md and its PDF
           (contribution/Abraham_Eapen_final_contribution.pdf): Abraham Eapen's final-milestone
           contribution statement (handout §12), signed 2026-12-05.
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-12-05, VS Code extension in
           WSL, directed by Abraham Eapen. No subagent. The PDF was rendered with markdown 3.7
           and weasyprint 63.1 in a throwaway venv (the same tools as report/render_pdf.py; not
           in requirements.txt).
prompts:   Abraham: "Walk me thru writing my contribution statement"; "generate a structure for
           the contribution statement"; "check my contribution statement references";
           "Update statement to say Claude Code wrote the notes and I checked them".
review:    Claude Code wrote the template, and the fact notes in parts 1 to 4 were then written
           by Claude Code from LEDGER entries 89 to 103, the commits and evidence/final/.
           Abraham checked them and gave the corrections: LEDGER 101's wording error was his
           catch and LEDGER 89's '&' bug was the agent's own fix; his checks of PRs #56, #58
           and #59 are as stated; his talk and report parts are as stated. Claude Code also
           corrected the reason for contract finding 3. Abraham chose to disclose in the
           statement that Claude Code wrote the notes and he checked them, rather than rewrite
           them; handout §12 asks for the statement in his own words, so this may cost marks.
checks:    Every commit SHA, LEDGER number, file path, line reference and count in the
           statement checked against the repository; the PDF rendered and read back (3 pages).
evidence:  Handout §12; LEDGER entries 89 to 103
risk:      The statement is not in Abraham's own words (disclosed in it). Part 4 names report
           sections and talk parts that do not exist yet.

## Entry 105
artifact:  FINAL.md (new, draft) and report/FINAL_REPORT.md (new, draft source for
           docs/final-report.pdf). The factual parts are drafted from the repository: deliverable
           table, Milestone 2 follow-up, scope, invariant table with current file:line and
           tests, test-order note, characterization findings, 5b, contract-check summary,
           mutation score and survivor table, traceability matrix, review-catch candidates; and
           report sections 1 to 9. Team decisions and own-words parts are [TEAM: ...]
           placeholders. Branch abraham/final-drafts.
           Commit: f467c2e (SHAs added 2026-12-05 from the commit messages; LEDGER 106).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-12-05, VS Code extension in
           WSL, directed by Abraham Eapen. No subagent.
prompts:   Abraham: "Draft the factual parts of FINAL.md and Final Report. Leave placeholders for
           Aditya and Ketan to review and fill in".
review:    Not yet reviewed by Aditya or Ketan. Claude Code left as placeholders everything the
           records do not show: team roles, the API-test review changes beyond LEDGER 85's, the
           plan change, the decisions on the four characterization findings, the end-to-end
           commits, the three review catches, and report sections 10
           (postmortem) and 11 (contributions), which the handout says must be the team's own
           words. It marks two gaps it found rather than filling them: no test tries to break
           INV-10, and none inserts a bad score for INV-8's database check.
checks:    Every file:line in the invariant table read back from the code at c187f2d; test names
           checked with grep; mutation numbers from evidence/final/mutation-backend*.txt; the
           report rendered at 11 pt with one-inch margins: 6 pages, so the team's sections must
           add 6 to 9 pages.
evidence:  Handout §9, §10; LEDGER 79 to 104
risk:      Not reviewed by the team. The tag final-tests-locked that LEDGER 86 names is not on
           origin; v1.0, the slides and the report PDF do not exist yet. At Abraham's
           request the backup demo video placeholder was left out of FINAL.md, as not
           required (handout §9 and §11b list it). The test
           counts in report §7 must be re-run at v1.0.


## Entry 106
artifact:  Gap check of the repository against the final-milestone handout, and the fixes that
           followed, on branch ketan/final-fixes: src/jobsboard/db/engine.py (every database
           session in UTC), scripts/mutation.sh and .gitignore (make mutation loads .env and
           fails when no mutant was tested), tests/test_inv_db_constraints.py (6 tests for
           INV-8 and INV-10) with their rows in FINAL.md's invariant table, a closing
           "Commit:"/"Ledger commit:" line with SHAs in 76 earlier entries, entries 107 and 108
           (added late), prompts/final_fixes_ketan_prompt.md, and prompts/README.md rows for it
           and for three prompt files the index lacked (entries 79 to 88).
           Commits: cb9a4b3, 41de579, ea3a748.
tool:      Claude (claude.ai agent session with a shell, built on Claude Code), Claude Opus 5.5
           (claude-opus-5-5), 2026-12-05, directed by Ketan Verma. No subagent.
prompts:   Ketan: the handout and the repository link; "run the document and compare the coverage
           against the repo"; "sure" to the fixes; "use /Users/mayra/cs690/CS690-Jobs-Portal".
           prompts/final_fixes_ketan_prompt.md
review:    Ketan Verma reviewed all five commits (cb9a4b3, 41de579, ea3a748, 2a79088, c7a7611)
           on 2026-12-05 and 2026-12-06 before pushing and accepted them without changes;
           nothing was rejected. Ran tests/test_inv_db_constraints.py and
           tests/test_admin_observability.py on an Intel Mac (macOS, Python 3.13.3,
           PostgreSQL 18.4 in Docker): 31 passed. Following the README on that Mac found three
           setup problems, recorded here and not fixed on this branch: make is missing until
           the Command Line Tools are installed (xcode-select --install); mutmut==3.9.0 does
           not install on an Intel Mac, because it needs libcst 1.9.0 or later, which has no
           Intel macOS wheel and failed to build from source (installed instead without
           mutmut, with argon2-cffi-bindings held at 25.1.0); and port 5433 was already in use
           by another PostgreSQL, so the db container stayed at Created (tests ran with the
           port moved to 5434 in an untracked compose.override.yaml).
           Claude's own changes to its first drafts: the mutation script first printed
           the last 25 lines of mutmut's log on failure, which showed only mutmut's traceback,
           not pytest's error (mutmut does not keep it), so it now checks the database URL up
           front and names the command that shows pytest's error. The SHA lines first labelled
           1e30e72 as the commit of entries 79 to 88; it only adds their ledger text, so those
           entries now say "Ledger commit". The audit's finding that entries 79 and 80 should
           name a subagent was wrong (79 creates the subagent files; 80 cites entry 87's run)
           and was dropped.
checks:    Full suite at 350bb91 on PostgreSQL 16 with TimeZone America/New_York: 800 passed,
           1 failed (test_admin_observability.py::test_ac35_...), 1 skipped (no clamd). After
           cb9a4b3 that file passes on the same database. scripts/mutation.sh in a fresh clone
           of this branch, nothing exported: without .env it exits 1 with the message; with it,
           107 / 107 killed, as in evidence/final/mutation-backend.txt. Each INV-8 and INV-10
           test fails with its constraint dropped from the test database (ck_scores_fit_score: 2
           failed; scores_pkey: 3 errors; posting_skills_posting_id_normalized_key: 1 failed) and
           passes with it restored. ruff check: all passed. Every AI-assisted commit up to
           350bb91 is now named by SHA in an entry (script over git log and LEDGER.md).
           evidence/final/green.txt is regenerated in the next commit.
evidence:  Handout §2c, §6c, §7, §8; INV-8, INV-10; AC-35
risk:      INV-10 is only partly enforced by the database: the unique constraint is on the
           normalized column, and nothing in PostgreSQL checks that normalized equals
           skill.strip().casefold(), so a direct insert of skill "JAVA" with normalized "JAVA"
           next to "java" is accepted. The 76 SHA lines are mapped from commit messages, not
           read back from each commit's diff; the seven S-19 commits, which name no entry, were
           matched to entries 93 to 97 by their content. The fixes ran on PostgreSQL 16 in
           a sandbox, not on 18.4 in Docker. The CI failure on 350bb91 is not fixed here
           (entry 108).

## Entry 107
artifact:  .github/CODEOWNERS (new): reviews on main are requested from the team; then Ketan
           added. Commits 3c023f6, b8876c4, merged in PR #58 (3e65ec7) by Abraham Eapen.
           Added late (2026-12-05, LEDGER 106): no entry covered these commits.
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-12-05, session
           https://claude.ai/code/session_01MLQkQhEqngB7ciCbEMYnSs (from the commit trailers).
prompts:   Not saved in prompts/; the session link above is the only record. The session was
           run by Aditya Pothuri (filled in 2026-12-08 at Abraham Eapen's word, LEDGER 120); the
           prompt's wording was not recorded.
review:    Aditya Pothuri completed PR #58; Abraham Eapen merged it on 2026-12-04. What was
           checked before the merge was not recorded (filled in 2026-12-08, LEDGER 120).
checks:    git show 3c023f6 b8876c4: one file, .github/CODEOWNERS, 6 lines then 3.
evidence:  Handout §8 (every AI-assisted commit named by SHA)
risk:      Whether the ruleset on main actually requires a code-owner review is a GitHub
           setting and is not visible in the repository; not checked.

## Entry 108
artifact:  .github/workflows/ci.yml: the record job checks out main with the deploy key in
           secret SCANRESULTS_DEPLOY_KEY so its push of scanresults.md can pass the review
           rule on main. Commit 8c0ac76, merged in PR #59 (9050e22) by Abraham Eapen.
           Added late (2026-12-05, LEDGER 106): no entry covered this commit.
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-12-05, session
           https://claude.ai/code/session_01MLQkQhEqngB7ciCbEMYnSs (from the commit trailer).
prompts:   Not saved in prompts/; the session link above is the only record. The session was
           run by Aditya Pothuri (filled in 2026-12-08 at Abraham Eapen's word, LEDGER 120); the
           prompt's wording was not recorded.
review:    Aditya Pothuri completed PR #59; Abraham Eapen merged it on 2026-12-04. What was
           checked before the merge was not recorded (filled in 2026-12-08, LEDGER 120).
checks:    The last scanresults.md entry is CI run 89 for f84fffc (commit 8ead609, 2026-12-04);
           none of the six merges since (PRs #56, #58 to #62) recorded one, and the CI run on
           350bb91 shows a failed check (Ketan's screenshot, 2026-12-05). In the sandbox,
           ruff check passes and the test suite passes on a UTC database, so lint and test are
           not the likely failure.
evidence:  Handout §8; scanresults.md
risk:      Which CI job fails on 350bb91 is not confirmed: the Actions log was not readable
           from the session. Likely the record job's push (secret missing, deploy key without
           write access, or deploy keys not a bypass actor on the ruleset); the security job
           could also fail on a newly published fixable HIGH or CRITICAL finding.

## Entry 109
artifact:  report/FINAL_REPORT.md, sections 1 to 9 brought up to date with main at 9b4c883 and
           expanded: stakeholder table (support admin), findings that changed the plan, the
           cut line and the built stories by area, INV-8 and INV-10 with their tests, UTC
           sessions, the nine agents by name, the handout check and PR #63, the verification
           table by kind with counts (808 tests: 807 passed, 1 skipped), mutation and
           fresh-clone findings, ledger facts, CI recording again from run 107; three
           screenshots from evidence/final/screens as Figures 1 to 3. Sections 10 and 11 left
           as placeholders with a list of facts for the team. report/render_final_pdf.py (new):
           renders the report at 11 pt with one-inch margins. prompts/final_report_update_ketan_prompt.md.
tool:      Claude (claude.ai agent session with a shell, built on Claude Code), Claude Opus 5.5
           (claude-opus-5-5), 2026-12-06, directed by Ketan Verma. No subagent.
prompts:   Ketan: "look for final report file /Users/mayra/cs690/CS690-Jobs-Portal and update".
           prompts/final_report_update_ketan_prompt.md
review:    Ketan Verma read report/FINAL_REPORT.md line by line on 2026-12-06 and accepted
           the changes to sections 1 to 9; nothing was changed or rejected. The numbers rest
           on the checks below, which Claude ran. The [TEAM] markers and sections 10 and 11
           stay for the team.
           Claude's own corrections before committing: its first draft said 30 entries
           name a subagent and 107 name Claude as the tool; a recount over the 108 numbered
           entries (the first count included the ledger's template block) gives 21 and 108.
           "Story rules" became "Story and portal rules", because the 307 tests include
           tests/test_portal_rules.py. Lists that the PDF renderer showed as run-on text got
           the blank line it needs.
checks:    At 9b4c883 on PostgreSQL 16 with TimeZone America/New_York: 807 passed, 1 skipped (no
           clamd); coverage 93.78% total, portal 95.6%. Test counts by kind from pytest
           --collect-only (307 + 237 + 196 + 31 + 23 + 7 + 6 + 1 = 808). Ledger counts by a
           script over the numbered entries. scanresults.md: run 107 for 74c289d, PASSED.
           Rendered with report/render_final_pdf.py: 11 pages before sections 10 and 11 are
           written.
evidence:  Handout §10 (final report); LEDGER 105, 106
risk:      The report is still a draft: about 40 [TEAM] markers, sections 10 and 11 unwritten,
           and docs/final-report.pdf not yet rendered or committed. The test counts are from a
           sandbox on PostgreSQL 16, not the Docker 18.4 setup; green.txt must be re-run at v1.0.
           The page count depends on the renderer's fonts; the team should check the PDF it
           commits.

## Entry 110
artifact:  tests/test_entry_points.py (new, 31 tests) for the three files no test ran:
           src/jobsboard/worker.py (worker_id, run_once, PeriodicChecks, main with --once and the
           loop), src/jobsboard/users.py (add, set-password, move-office, the password prompt,
           argument errors) and src/jobsboard/logging_setup.py (one handler, idempotent, LOG_LEVEL,
           format). Each calls the real function; only the job queue, time.sleep, the password
           prompt and the start-up's Tesseract and context are replaced. The admin-command tests
           write to the test database. report/FINAL_REPORT.md §7 updated with the new counts.
tool:      Claude (claude.ai agent session with a shell, built on Claude Code), Claude Opus 5.5
           (claude-opus-5-5), 2026-12-06, directed by Ketan Verma. No subagent.
prompts:   Ketan: "can you try to fix the gaps for worker.py 0% (70 lines) … users.py 0% (46 lines)
           … logging_setup.py 43.8%". prompts/final_report_update_ketan_prompt.md
review:    Ketan Verma reviewed tests/test_entry_points.py and the report update in full on
           2026-12-06 and approved them for pushing, without changes; nothing was rejected.
           The checks below were run by Claude. Corrections made before the commit, all by
           Claude: the first draft left the two `if __name__ == "__main__"` lines uncovered
           (98.6% and 97.8%), so a test now runs each module as `python -m` with --help; one
           of the nine mutation checks first failed to apply (wrong indentation in the search
           text) and was redone, and then failed a test like the other eight; and the commit
           was rebased onto Ketan's two review commits (8f4c2f7, d714406) so the branch stays
           in a straight line.
           Ketan Verma then re-ran the full suite himself at fc4e83f, after this entry was
           merged (PR #64), on his Intel Mac with PostgreSQL 18.4 in Docker: 833 passed,
           6 skipped (5 OCR tests without Tesseract, 1 live ClamAV check), coverage 96.55%,
           locks unchanged (evidence/final/green.txt).
checks:    tests/test_entry_points.py: 31 passed; coverage of the three files 100% (was 0%, 0% and
           43.8%). Nine deliberate bugs, one at a time, each made a test fail: the worker sleeping
           after a job, the deadline check every loop, --once skipping its job, no repeat-password
           check, a wrong exit code, move-office doing nothing, a second log handler, LOG_LEVEL
           ignored, logs to stdout; the files restored after each. Whole suite on PostgreSQL 16
           with TimeZone America/New_York: 838 passed, 1 skipped (no clamd); total coverage 96.50%
           (was 93.78%), portal 95.6%. ruff check passed.
evidence:  Handout §6 (test strength); AC-29 (move-office)
risk:      Coverage now says these lines run, not that the worker behaves under a real queue: the
           loop test replaces claim_job and execute_job, and the runner's own tests cover those.
           The runpy test re-imports the two modules in-process (a RuntimeWarning is silenced).
           evidence/final/coverage-backend.txt and green.txt still show the older numbers until
           they are re-run at v1.0.

## Entry 111
artifact:  report/FINAL_REPORT.md §7: the whole-suite row, the coverage row and the note under the
           table now quote Ketan Verma's run at fc4e83f (evidence/final/green.txt, which Ketan
           committed in 618f09b); LEDGER entry 110's review gains one sentence recording
           that re-run.
tool:      Claude (claude.ai agent session with a shell, built on Claude Code), Claude Opus 5.5
           (claude-opus-5-5), 2026-12-06, directed by Ketan Verma. No subagent.
prompts:   Ketan: "yes please", to updating the report's numbers to his run and adding his re-run
           to entry 110. prompts/final_report_update_ketan_prompt.md (same session)
review:    Ketan Verma approved the plan for these edits ("yes please") before Claude wrote
           them, then read the three report lines and the sentence in entry 110 and approved
           them without changes; no issues found, nothing rejected.
checks:    The numbers come from evidence/final/green.txt as Ketan's run wrote it: 833 passed,
           6 skipped, coverage 96.55%, both exit codes 0, empty lock diff; green.txt itself was
           produced by the tools and not edited.
evidence:  Handout §7, §10 (final report)
risk:      Report §7's counts by kind still come from the sandbox collection on 2026-12-06; they
           add up to the same 839 tests but were not recounted on Ketan's Mac. If main changes
           before v1.0, green.txt and these lines go stale again.

## Entry 112
artifact:  contribution/Aditya_Pothuri_final_contribution.md and its PDF
           (contribution/Aditya_Pothuri_final_contribution.pdf): Aditya Pothuri's final-milestone
           contribution statement (handout §12), signed 2026-12-08.
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-12-08, a Claude Code session in
           the team's project, directed by Aditya Pothuri (ap3478). No subagent. The PDF was
           rendered with markdown 3.7 and weasyprint 63.1 in a throwaway venv (the same tools as
           report/render_pdf.py; not in requirements.txt).
prompts:   Aditya: "create my contribution statement similar to [Abraham's] based on everything I
           have done, reviewed and approved"; "include the design decisions related to database,
           observability platform, etc"; "For 4: Talk, Workflow, orchestration, what each agent
           does"; "slightly change the format so its not an exact of Abraham's document"; "remove
           the report section ... and sign it digitally for me as Aditya Pothuri and todays date";
           "push these as PR to the repo". Not saved in prompts/.
review:    Claude Code wrote every note from the commits, the PRs and reviews on GitHub (PRs #1 to
           #66), LEDGER entries 25 to 105, the ADRs and the ruleset on main. Aditya chose the talk
           topics, asked for the report part to be removed, and asked for the statement to be
           signed in his name. Claude Code added an "Open points" note (PRs #1 to #55 merged without
           a second member's approval; adjudications still marked not yet reviewed) because the
           ledger records it; Aditya kept it. An example of the agent inventing ADR reviewers
           (e3d5362, fixed in a98869f) was offered but not added, as Aditya did not ask for it.
checks:    Every commit SHA, PR number, LEDGER number and count in the statement checked against
           the repository and the GitHub API; the PDF rendered and read back (4 pages).
evidence:  Handout §12; LEDGER entries 25 to 105; docs/adr/0001, 0003
risk:      The statement is not in Aditya's own words (disclosed in it). It was signed at Aditya's
           request by Claude Code, not typed by him.

## Entry 113
artifact:  docs/final-slides.pdf (handout §11), a PDF export of Ketan Verma's deck
           CS690_Jobs_Portal_Overview.pptx. Branch abraham/final-slides, commit 9a590d8, merged as
           PR #66. Recorded after the merge: the commit had no ledger entry (LEDGER 115).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-12-07, directed by Abraham Eapen.
           No subagent.
prompts:   Abraham asked for the slides PDF to be added to the repository. Not saved in prompts/.
review:    Abraham Eapen opened the PR and merged it; the deck's content is Ketan's (Presentation:
           led by Ketan Verma, FINAL.md §2).
checks:    None recorded at the time beyond the commit; recorded now from git show 9a590d8 (one
           file, docs/final-slides.pdf).
evidence:  Handout §11; PR #66
risk:      If the deck changes, the PDF must be exported again.

## Entry 114
artifact:  FINAL.md: §2 team roles table filled (who led and reviewed each part); the repository
           line no longer says "private; grader access: [TEAM: confirm]"; a review catch "8a"
           (the logging plan, LEDGER 75 to 76) added under §8. Branch docs/final-md-team-edits,
           commit d83a279, merged as PR #68. Recorded after the merge: the commit had no ledger
           entry (LEDGER 115).
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5) (Co-Authored-By line in d83a279),
           2026-12-08, directed by Aditya Pothuri.
prompts:   Not recorded in the commit or in prompts/.
review:    Aditya Pothuri chose the roles and the catch (commit message: "Aditya's edits");
           Abraham Eapen merged PR #68.
checks:    Recorded now from git show d83a279: FINAL.md only, 12 insertions, 7 deletions; the
           INV-8 and INV-10 rows unchanged.
evidence:  Handout §12 (roles); LEDGER entries 75, 76
risk:      The roles table is the team's statement of who did what; each member should confirm
           their own rows before submission.

## Entry 115
artifact:  FINAL.md fixes after PR #68. §8: the "## 8a" heading and paragraph moved into the
           candidates table as a row for entries 75 and 76 (in entry order), worded in the third
           person ("Aditya's approved plan" for "your approved plan") with the commits 1a282de and
           5bad993 and the rule it names (AGENTS.md rule 1); "How" taken from LEDGER 76 (found by
           Claude Code after the merge and reported to Aditya); "What would have happened
           otherwise" left [TEAM]. §1: Slides row now names PR #66 and LEDGER 113 instead of
           "[TEAM: not yet made]"; Ledger row says entries 1 to 115. LEDGER entries 113 and 114
           record PRs #66 and #68, which had none. Branch abraham/final-md-fixes.
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-12-08, directed by Abraham Eapen.
           No subagent.
prompts:   Abraham: "yes, fix those on a branch with a ledger entry", after Claude Code listed
           the missing ledger entry, the 8a wording and place, and the stale slides row.
review:    Abraham Eapen asked for these fixes; the other [TEAM] markers (Owners line, tags,
           §3 open decisions, scenario status, catch outcomes) are left for the team.
checks:    Facts checked against LEDGER 75 and 76, AGENTS.md rule 1, git show 9a590d8 and
           d83a279. No code or test changed.
evidence:  LEDGER entries 75, 76; PRs #66, #68
risk:      LEDGER 76 says Claude Code found the logging problem itself, so as a "review catch" by
           the team it is weaker than the others; the team may choose not to use it.

## Entry 116
artifact:  FINAL.md completed against handout §9: header note; deliverables rows (tags, report,
           backup recording); §3a decisions on the flaky login test and reviewer findings 1 and 5;
           §3b "Does not work" for S-1 and S-3; §5 the reason for the order of work, the two API-test
           review changes (both a8d385e) and the plan change; §6 a decision on each
           characterization finding and the contract-check answers pasted in; §7 what the
           mutation score says and the end-to-end commit (9fb8df2) for every AC; §8 the three
           chosen review catches; §9 backup recording (none). docs/plans/backend-plan.md "Changes
           to this plan" row 1. ADR 0001, 0002 and 0003: who decided, and 0003 accepted. README
           "Run it": make on macOS, and "Known setup issues" (Intel Mac mutmut, port 5433, the WSL2
           flaky test). report/FINAL_REPORT.md sections 1 to 9 and 11: every [TEAM] marker except
           section 10 resolved, ledger counts updated, the three catches copied from FINAL.md, and
           the contributions table from FINAL.md §2. Branch abraham/final-md-fixes.
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-12-08, VS Code extension in WSL,
           directed by Abraham Eapen. No subagent. The report was rendered to a scratch PDF with
           report/render_final_pdf.py (markdown 3.7, weasyprint 63.1 in a throwaway venv) to count
           pages: 12 before these edits, section 10 still empty.
prompts:   Abraham: "lets complete out the FINAL.md and report/FINAL_REPORT.md. prompt me for any
           questions or validation." Not saved in prompts/.
review:    Abraham Eapen made every decision through questions Claude Code asked: flaky test kept
           as a known risk; reviewer finding 1 acknowledged, 5 rejected; the one API-test review
           change split into its two parts (removing the __getattr__, and the plugin lookup with
           __init__.py added), saying both came from one review; plan change = the S-3 tie-break
           (A-18); characterization findings 1 to 3 bugs kept as known risks, 4 intended; scope
           limits (no moves out of Offer; rule-based fallback; unscored listed last); catches 85
           (talk), 102, 11/13; no backup video; ADR 0001 decided by Aditya on 2026-11-15, ADR 0002
           by the team in Milestone 1, ADR 0003 accepted; framing, talk findings and non-goals
           confirmed; README note for the Mac issues. He read and approved all the prose Claude
           Code drafted (order of work, mutation meaning, "otherwise" cells, report §6 work split,
           report §8). Claude Code changed on its own: report §6 said every pull request had a
           code-owner approval, which the ledger contradicts (that rule began 2026-12-05); a first
           draft cited E-12 as the reason for the tie-break, replaced by A-18 and plan v2's Q-6
           note; ADR 0002 was first written as Abraham's call before he was asked, then corrected
           to the team.
checks:    No code or test changed: git diff --stat fc4e83f HEAD -- src tests requirements.txt
           Makefile compose.yaml .coveragerc setup.cfg pytest.ini → no output, so
           evidence/final/green.txt still holds. Ledger counts recounted: 115 entries before this
           one, 19 name a subagent in the tool field (the draft's 21 used another count). Facts
           checked against LEDGER 11, 75, 76, 81, 85, 86, 102, 106, pipeline.py:44-51, the ADRs,
           the evidence log (A-18, Q-6, Q-13) and docs/final/contract-check-answers.md.
evidence:  Handout §1, 2c, 4b, 4c, 5a, 5c, 6c, 6d, 7, 8, 9, 10, 11b
risk:      Report section 10 (postmortem, risk table, next features) is still empty and must be in
           the team's words before the PDF is rendered. Tags final-tests-locked and v1.0 and the
           release do not exist on GitHub yet. The README port-5433 steps were not tried on a
           machine with the port in use. Aditya and Ketan have not yet seen these decisions.

## Entry 117
artifact:  report/FINAL_REPORT.md section 10: a structure for the postmortem, with no content.
           Headings 10.1 to 10.5 (what worked; what failed or surprised us; what we would do
           differently; known risks and limits; what we would build next), a [TEAM: …] question
           prompt under each, and a risk table with ten risk names from the record and empty
           likelihood, impact and action columns. FINAL.md deliverables row: entries 1 to 117.
           Branch abraham/final-md-fixes.
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-12-08, VS Code extension in WSL,
           directed by Abraham Eapen. No subagent.
prompts:   Abraham: "generate a structure for the postmortem section". Not saved in prompts/.
review:    Claude Code wrote only headings, questions and risk names; no judgments, likelihoods,
           impacts or features, because the handout requires the postmortem to be the team's own
           words. The risk names come from the ledger's risk fields, FINAL.md §6 and the report's
           section 7, the list the earlier draft already held, plus characterization findings 2
           and 3, which the team called bugs (LEDGER 116). Abraham to read it before the team
           fills it.
checks:    Each cited source checked: S-9 OQ-4 (docs/design/S-9.md line 61), Q-3 and Q-13
           (evidence/evidence_log.md), LEDGER 106, docs/final/design-review-abraham.md.
evidence:  Handout §10 (postmortem), AI policy
risk:      The questions under each heading may steer what the team writes; the team should
           answer from its own experience and drop any question that does not apply.

## Entry 118
artifact:  report/FINAL_REPORT.md section 10 (postmortem) filled: 10.1 and 10.2 from Abraham
           Eapen's draft; 10.3 from his draft with five corrections; 10.4 risk table (ten rows)
           and 10.5 (four features in priority order) from his choices. FINAL.md deliverables
           row: entries 1 to 118. Branch abraham/final-md-fixes.
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-12-08, VS Code extension in WSL,
           directed by Abraham Eapen. No subagent.
prompts:   Abraham: "prompt me for the postmortem section by section and I will provide points";
           his pasted draft of 10.1, 10.2 and notes for 10.4 and 10.5 ("review and update in
           file"); his pasted 10.3 ("Review 10.3 Response"); "update with fixes and then move to
           10.4"; "prompt me to finish". Not saved in prompts/.
review:    Handout AI policy: the postmortem is the team's own words, AI may polish wording only
           and must say so. 10.1 and 10.2 are Abraham's text, put into lists. Claude Code checked
           every fact in them against the repository; all held except 10.2's "silently stopped",
           which LEDGER 108 contradicts (the record job's push was blocked by the new review rule
           and CI showed a failed check). In 10.3 Claude Code pointed out five problems and
           Abraham asked for them to be fixed: the SHA of the commit that holds a ledger entry
           does not exist when the entry is written (point 3); the CI cause and "scheduled jobs"
           (point 6); the zero-mutant check already exists, 41de579 (point 4); the test-writer's
           real workaround was not covered (point 5); CODEOWNERS already existed and the early
           merges had no second approval (point 2). 10.4 and 10.5: Abraham chose every rating,
           action, feature, the order and the reason for #1 from options Claude Code offered,
           which Claude Code then put into sentences; Claude Code wrote the options, so their
           wording is partly Claude's. The note at the head of section 10 says all of this.
checks:    Commits and dates in 10.1 and 10.2 checked (a8d385e, 41de579, cb9a4b3, 74c289d,
           fe749ff, 6889508, 892f10f; the scan record gap 2026-12-04 to 2026-12-06). Rendered with
           report/render_final_pdf.py to a scratch PDF: 16 pages, the body ending about halfway
           down page 16, so about half a page over the handout's 15.
evidence:  Handout §10 (postmortem), AI policy
risk:      The report is about half a page over 15 pages. 10.4 and 10.5 were picked from options
           Claude Code wrote; a grader may not count them as fully the team's own words. Aditya
           and Ketan have not read section 10.

## Entry 119
artifact:  report/FINAL_REPORT.md: §3's "Other stories built" table and Figure 3 (Sam's own
           application page, an S-2 and S-13 screen) moved to a new Appendix A (Figure 3 renamed
           Figure A1); §3 points to it. FINAL.md deliverables row: entries 1 to 119. Branch
           abraham/final-md-fixes.
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-12-08, VS Code extension in WSL,
           directed by Abraham Eapen. No subagent.
prompts:   Abraham chose "Appendix: other stories + Fig. 3" when asked how to bring the report
           within 15 pages. Not saved in prompts/.
review:    Abraham chose the option; Claude Code moved the text without changing it.
checks:    Rendered with report/render_final_pdf.py to a scratch PDF: 16 pages; the body (sections
           1 to 11) ends on page 15, and the references and Appendix A start on page 16, which the
           handout does not count.
evidence:  Handout §10 (12 to 15 pages; appendices not counted)
risk:      The body ends at the bottom of page 15, so any later addition pushes it over again;
           re-render and count before committing docs/final-report.pdf.

## Entry 120
artifact:  LEDGER entries 107 and 108: the [TEAM] markers in their prompts and review fields
           filled in. Branch abraham/final-md-fixes.
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-12-08, VS Code extension in WSL,
           directed by Abraham Eapen. No subagent.
prompts:   Abraham: "Aditya completed PRs #58 and #59. fill his name in placeholder". Not saved in
           prompts/.
review:    Abraham Eapen stated that Aditya Pothuri completed PRs #58 and #59. The merger (Abraham
           Eapen, 2026-12-04) comes from the merge commits 3e65ec7 and 9050e22. Claude Code did not
           invent a prompt summary or a review checklist: both entries now say those were not
           recorded.
checks:    git log --merges: 3e65ec7 (PR #58) and 9050e22 (PR #59), both by Abraham Eapen on
           2026-12-04. grep '\[TEAM' LEDGER.md: only quotations of markers remain
           (in entries 105, 109, 114 to 117 and this one), no open marker.
evidence:  Handout §8 (review field: what you read, changed, rejected)
risk:      Entries 107 and 108 still have no record of what was reviewed before the merges;
           Aditya could add a line if he remembers.

## Entry 121
artifact:  docs/final-report.pdf (handout §10), rendered from report/FINAL_REPORT.md at 584645d.
           FINAL.md deliverables row: entries 1 to 121. Branch abraham/final-md-fixes.
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-12-08, VS Code extension in WSL,
           directed by Abraham Eapen. No subagent. Rendered with report/render_final_pdf.py
           (markdown 3.7, weasyprint 63.1 in a throwaway venv, not in requirements.txt).
prompts:   Abraham: "Render docs/final-report.pdf". Not saved in prompts/.
review:    Claude Code looked at every page as an image: the three figures and the architecture
           diagram render; sections 1 to 11 end on page 15; references and Appendix A are on
           page 16. One cosmetic flaw left: the "Three review catches" line ends page 10 and its
           table starts page 11. Abraham has not yet read the PDF.
checks:    16 pages (pypdf); no "[TEAM" in the extracted text.
evidence:  Handout §10; LEDGER 116 to 119
risk:      The PDF is a copy: any later edit to report/FINAL_REPORT.md needs a re-render and a
           page count. Aditya and Ketan have not reviewed the report.

## Entry 122
artifact:  docs/plans/backend-plan.md "Read this first": the instruction "Team: say in FINAL.md
           that the ordering differs and why, and record your own change to this plan below"
           replaced by a pointer, since both are done (FINAL.md §5; "Changes to this plan" row 1,
           LEDGER 116). FINAL.md deliverables row: entries 1 to 122. Branch abraham/final-md-fixes.
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-12-08, VS Code extension in WSL,
           directed by Abraham Eapen. No subagent.
prompts:   Abraham: "fix the backend-plan line and push the branch". Not saved in prompts/.
review:    Abraham asked for the fix after Claude Code reported it as the last open team marker
           outside the ledger's quotations. One sentence changed; no plan content changed.
checks:    git grep for "[TEAM", "TODO (team)" and "**Team:" outside LEDGER.md and prompts/ → no
           open marker.
evidence:  Handout 4c
risk:      The pointer is only as good as FINAL.md §5: if that section is edited before v1.0,
           this line must still match it. The plan was still written after the build (its first
           paragraph says so).

## Entry 123
artifact:  Tag final-tests-locked on 71c9936 ("Lock tests/api: deny rule in .claude/settings.json",
           2026-11-28), created and pushed to origin on 2026-12-08 (handout 4b). LEDGER 86 names
           this commit as tagged, but no tag was on origin or in Abraham's clone until now.
           FINAL.md deliverables row: entries 1 to 123. Branch abraham/final-md-fixes.
tool:      Claude Code, Claude Opus 5.5 (claude-opus-5-5), 2026-12-08, VS Code extension in WSL,
           directed by Abraham Eapen. No subagent.
prompts:   Abraham: "create the final-tests-locked and v1.0 tags"; then chose "Push it now" for
           final-tests-locked and "Wait until merged" for v1.0. Not saved in prompts/.
review:    Abraham decided both. v1.0 was not created: it must be the final commit on main, and
           this branch (report PDF, finished FINAL.md) and the slides are not merged yet.
checks:    git merge-base --is-ancestor 71c9936 origin/main → yes. git diff --stat
           final-tests-locked HEAD -- tests/api tests/acceptance tests/test_s1_pipeline.py
           tests/test_s3_ranking.py → no output (the locks held). git ls-remote --tags origin
           shows final-tests-locked.
evidence:  Handout 4b, 4f
risk:      The tag is a lightweight tag made on 2026-12-08, twelve days after the lock commit; its
           date cannot show it was made at lock time. The lock check must run again before v1.0.

## Entry 124
artifact:  contribution/Ketan_Verma_final_contribution.md and its PDF
           (contribution/Ketan_Verma_final_contribution.pdf): Ketan Verma's final-milestone
           contribution statement (handout §12), signed 2026-12-09. Branch ketan/final-contribution.
tool:      Claude (claude.ai agent session with a shell, built on Claude Code), Claude Opus 5.5
           (claude-opus-5-5), 2026-12-09, directed by Ketan Verma. No subagent. The PDF was
           rendered with markdown 3.7 and weasyprint 63.1 (as for LEDGER 112; not in
           requirements.txt).
prompts:   Ketan: "does the repo contains my statement from ketan verma as well"; "can you please
           create one"; "do i need to upload both"; "can you please push this"; and "Yes, sign it"
           when asked whether to sign it as /s/ Ketan Verma with today's date. Not saved in prompts/.
review:    Claude wrote every note from the repository: commits and PRs #63 to #66, LEDGER
           entries 25 and 106 to 113, FINAL.md §2, and Ketan's Milestone 1 statement. Ketan
           confirmed the statement is accurate and asked for it to be signed in his name.
           The interview is labelled INT-03 as in docs/interviews and participation.md; Ketan's
           Milestone 1 statement labels the same interview INT-01.
checks:    Every commit SHA, PR number, LEDGER number and count in the statement checked against
           git log and LEDGER.md at origin/main; the PDF rendered and read back (3 pages).
evidence:  Handout §12; LEDGER entries 25, 106 to 113
risk:      The statement is not in Ketan's own words (disclosed in it). It was signed at Ketan's
           request by Claude, not typed by him.
