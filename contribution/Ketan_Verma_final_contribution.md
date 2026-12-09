# Final Contribution Statement

| | |
| --- | --- |
| **Member** | Ketan Verma (`kverma19863020`) |
| **Role** | Tech Lead; lead for test-strength work and the presentation (FINAL.md §2) |
| **Project** | Internal Jobs Board Portal, CS 690 |
| **Team** | Ketan Verma, Aditya Pothuri, Abraham Eapen |

**Summary.** I ran user interview INT-03 in Milestone 1. In the final milestone I checked the
repository against the handout and fixed what that check found: a time-zone bug, a broken
mutation-test setup, and missing tests for two invariants. I raised backend coverage from 93.8%
to 96.6%, brought the final report's sections 1 to 9 up to date, re-ran the whole suite on my own
machine for the evidence file, and made the presentation deck. My work reached `main` through
PRs #63, #64 and #65, each reviewed and merged by Abraham Eapen.

## 1. Milestone 1

- **Interview INT-03.** I interviewed a senior developer who was also the hiring manager for
  one role on a bank eTrading team. It was a 20-minute in-person conversation on 2026-11-04,
  with handwritten notes. The write-up is in `docs/interviews/INT-03.md`. Abraham committed the
  team's interview notes and participation details (`d984dd1`, `e28dc0f`).
- **Milestone 1 contribution statement** (`contribution/ContributionStatement_KetanVerma.docx`,
  `bb755b7`, 2026-11-09).

## 2. Ownership in the build plan

The build plan assigned me `docs/architecture.md`, the Scout (AG-5, skill extraction), Gauge
(AG-6, scoring) and Narrator (AG-7, explanation) agents, and S-18 (LEDGER 25). These parts
were built in Aditya's sessions from 2026-11-14 to 2026-11-17 and committed under his name, so
the git history does not show them as mine.

## 3. Final milestone: work I directed and reviewed

**Tool.** Claude (a claude.ai agent session with a shell, built on Claude Code), Claude Opus 5.5
(`claude-opus-5-5`), 2026-12-05 to 2026-12-07. Prompts are in
`prompts/final_fixes_ketan_prompt.md` and `prompts/final_report_update_ketan_prompt.md`. In
each case I approved the plan before any file changed, read every commit before pushing, and
recorded my review in the LEDGER.

| What | Commits / PR | LEDGER |
| --- | --- | --- |
| **Gap check against the handout.** I gave the agent the handout and the repository and had it compare them. Its findings led to the four fixes below. | branch `ketan/final-fixes`, PR #63 | 106 |
| **UTC database sessions.** `test_ac35` in `test_admin_observability.py` failed on a PostgreSQL whose TimeZone was America/New_York. Every session is now pinned to UTC, and the test passes on that database. | `cb9a4b3` | 106 |
| **`make mutation`.** It now loads `.env` and fails when no mutant was tested, instead of reporting success. 107 of 107 mutants killed in a fresh clone. | `41de579` | 106 |
| **INV-8 and INV-10 tests** (handout §2c). `tests/test_inv_db_constraints.py` has 6 tests that try to break the fit-score range, the one-score-per-application rule and the no-duplicate-skill rule, in the database and through the API. Each test was confirmed to fail with its constraint dropped. They are listed in FINAL.md's invariant table. | `ea3a748` | 106 |
| **LEDGER SHAs.** Every AI-assisted commit is now named by SHA (76 entries), entries 107 and 108 were added for commits that had none, and the prompt index was completed. | `2a79088` | 106 to 108 |
| **Final report, sections 1 to 9.** Brought up to date with `main`, three screenshots added, and `report/render_final_pdf.py` written. I read it line by line before pushing. | `305380f`, PR #64 | 109 |
| **Coverage gaps.** I asked for tests for the three files no test ran. `tests/test_entry_points.py` (31 tests) covers `worker.py`, `users.py` and `logging_setup.py`, taking them from 0%, 0% and 43.8% to 100%. Nine deliberate bugs were each caught by a test. | `b0a2607`, PR #64 | 110 |
| **`green.txt` on my own machine.** I re-ran the whole suite myself at `fc4e83f` on an Intel Mac with PostgreSQL 18.4 in Docker: 833 passed, 6 skipped, coverage 96.55%, locked tests unchanged. Report §7 quotes this run. | `618f09b`, `759c46b`, PR #65 | 110, 111 |
| **Presentation deck** `CS690_Jobs_Portal_Overview.pptx`, exported as `docs/final-slides.pdf`. | `9a590d8` (committed by Abraham), PR #66 | 113 |

## 4. Review

**What I verified myself**
- I ran `tests/test_inv_db_constraints.py` and `tests/test_admin_observability.py` on my Intel
  Mac: 31 passed.
- I ran the full suite for `evidence/final/green.txt` (see above).
- Following the README on an Intel Mac found three setup problems. I recorded them in LEDGER
  106 rather than fixing them on that branch:
  - `make` is missing until the Command Line Tools are installed.
  - `mutmut==3.9.0` does not install on an Intel Mac.
  - Port 5433 was already in use by another PostgreSQL.

**Where the agent's output was corrected before committing** (LEDGER 106, 109, 110)
- An audit finding that entries 79 and 80 should name a subagent was wrong and was dropped.
- The first ledger count was wrong (30 subagent entries instead of 21) and was recounted.
- The first draft of the entry-point tests left two lines uncovered, so a test was added.

**Known limits I accept** (LEDGER 106, 110)
- INV-10 is only partly enforced in the database: nothing checks that the normalized column
  matches the skill text.
- The entry-point tests replace the job queue, so they do not exercise a real queue.

## 5. Presentation and report

- **Presentation:** I led it and built the deck (summary, how it works, who did what).
- **Report:** sections 1 to 9 updated (LEDGER 109, 111). Sections 10 and 11 were left for the
  team, as the handout requires.

## How AI was used for this statement

Claude (Claude Opus 5.5) drafted this statement from the repository: commits, PRs #63 to #66,
LEDGER entries 25 and 106 to 113, and FINAL.md. I checked each line against what I did and
decided, and corrected anything that was wrong.

I confirm that this statement is accurate, and that I can explain any part of the submission
I am credited with.

**Signature:** /s/ Ketan Verma  **Date:** 2026-12-09
