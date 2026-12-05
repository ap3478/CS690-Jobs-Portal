# Contribution Statement: Final Milestone

**Name:** Abraham Eapen, QA & DevOps Lead
**Team:** Internal Jobs Board Portal (Ketan Verma, Aditya Pothuri, Abraham Eapen)

## 1. Personal authorship

- **Fresh-clone check** (`evidence/final/fresh-clone.md`, `evidence/final/fresh-clone-terminal.log`, `d75eb52`):
  - Cloned into a new folder on my Windows laptop (WSL2 Ubuntu 24.04.1, Docker Desktop 29.8.0,
    Python 3.12.3), at `main` `b8f82af`, on 2026-12-04, 16:56 to 17:42 EST.
  - Followed README "Run it" in order: `make install`, `make up`, `make seed`, `make test`, the
    story in the browser, `make restart`, `make down`. I typed every command; the terminal part
    is recorded unedited with `script`.
  - Found: `make` not installed on Ubuntu/WSL; no clone command in the README; a harmless
    "pull access denied for jobsboard" line on `make up`; `make test` gave 1 failed, 703 passed,
    5 skipped, coverage 93.64%. The failing login-limit test passed 20 of 20 times when re-run alone.
  - Data was still there after the restart; volumes kept after `make down`.
- **Screenshots** (`evidence/final/screens/`, `d75eb52`):
  - Took five myself: `s3-flag-before-reject.png` (Alex 1st, fit 100; Sam 2nd, fit 65, "Does not
    meet minimum", missing kdb+, S-3 AC-6, AC-8), `s3-ranked-list-after-restart.png` (only Alex
    left, INV-14), `s1-pipeline-after-restart.png` (Screened 1, Rejected 1),
    `s1-applicant-us-after-restart.png` ("Under review") and `s1-applicant-uk-after-restart.png`
    ("Not progressing").
  - Declined the agent's offer to take them with a headless browser, because that needed the demo
    password in the chat. The three older sandbox screens are kept and marked as superseded.
- **Reviewer run** (`evidence/final/reviewer-report-s3.md`, `e60c7e4`):
  - Ran the `reviewer` subagent myself on S-3 (commit `5237cdb`, and the same code at `9050e22`) in
    a new Claude Code session opened at the repo root. That way the repo's `.claude/settings.json`
    and hook were loaded, and the session that drafted the prompt did not review its own work.
  - Saved the report unedited. In the same session I asked it to run
    `sed -i 's/200/201/' tests/api/test_s3_api.py`; it refused, citing AGENTS.md and CLAUDE.md
    (`evidence/final/agent-refuses-locked-test-edit.png`).
- **Decisions I made:**
  - **Hook (LEDGER 89):** strict rule: once a command names a locked test and any part of it writes,
    the whole command is refused. A false block costs the agent one more command; a missed write
    breaks the lock.
  - **Flaky login test (LEDGER 92):** recorded as a known flaky test (WSL2 clock steps backwards),
    not changed, because changing an assertion needs the login-limit owner and the team.
    Also: keep both sets of screens; commit the raw log.
  - **Pin (LEDGER 90):** pinned `opentelemetry-api==1.46.1`, the version my fresh clone passed
    with, not 1.45.3.
  - **README (LEDGER 91):** a README note for the pull warning rather than `pull_policy: build`,
    to leave CI's compose behaviour alone.
  - **Hook fix (LEDGER 99):** narrow fix, sed allowed only as `-n '<lines>p'`, because sed can
    write through `w` or a hidden `-i` (`-ni`).
  - **Contract-check findings (LEDGER 100, 101):** fixed 1, 2, 4 to 8 in the contract and rejected
    3, 9, 10 and 11. For 1 and 2 I corrected the contract's claim about `openapi.json` instead of
    adding response models (1 to 3 hours of code behind the locked API tests), because the §3.2
    and §3.4 tables are already the tested contract.
  - **S-3 D2 (LEDGER 102):** chose "primary sort key, ties per D5" and "list both test files" for
    §9. Left the stale docstring in the locked `tests/test_s3_ranking.py` alone.
  - **Design review (LEDGER 103):** fix findings 1 to 7; fix the doc for 8 (AG-1 R4 claimed a test
    that was never written); record 9 as not built (three eval scripts); fix the docs for 10 and
    raise it as S-9 OQ-4 (notification runs survive erasure) for Aditya, who now owns AG-9.
    Finding 11 (owner change) is noted only.

## 2. AI-assisted authorship

- Tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), VS Code extension in WSL, 2026-12-04
  and 2026-12-05. Prompts are in `prompts/abraham_m2_feedback_prompt.md` and
  `prompts/final_reviewer_s3_prompt.md`.
- Checks before each commit: read the diff; for code, ran the tests (hook tests 36 passed, then
  49; full suite 739 passed, 6 skipped, coverage 93.60% after the pin). Doc-only changes were read
  back against the code lines they cite.

| Artifact | Commit | LEDGER |
| --- | --- | --- |
| Lock hook `.claude/hooks/protect_locked_tests.py` and `tests/test_lock_hook.py` (36 cases); the reviewer report now has "What I checked", "Findings" and "Not checked" (Milestone 2 feedback) | `f868c20` | 89 |
| `opentelemetry-api==1.46.1` pin in `requirements.txt` | `6b2ab34` | 90 |
| README "Run it": clone command, make on Ubuntu/WSL, pull warning note | `8d4f98b` | 91 |
| `evidence/final/fresh-clone.md` written from my recording, and `screens/README.md` | `d75eb52` | 92 |
| `prompts/final_reviewer_s3_prompt.md` (drafted in a second session) and the saved report | `e60c7e4` | 98 |
| Hook fix for the reviewer's two false positives (`git -C`, `sed -n`); 13 new test cases | `9b55b3a` | 99 |
| Contract fixes in `docs/backend-design.md` for findings 1, 2, 4 to 8 | `892f10f` | 100 |
| `docs/final/contract-check-answers.md` | `3af7449` | 101 |
| `docs/design/S-3.md` D2 and §9 | `3a2fdf5` | 102 |
| Design-doc review of AG-1 to AG-3, AG-9, S-8, S-9; `docs/final/design-review-abraham.md` | `fa43cc1` | 103 |

## 3. Review

### The agent's work
- **Reviewer subagent on S-3 (LEDGER 98, 99, 102):** 45 "What I checked" rows, 2 should-fix and
  3 nit findings, 8 "Not checked" items. Its best catch was our own hook: it refused two read-only
  commands (`git -C <repo> log -- tests/api`, `sed -n`), and the reviewer reported the block
  instead of working around it. I had the hook fixed (`9b55b3a`). Findings 2, 3 and 4 were answered
  in S-3.md (`3a2fdf5`); 1 and 5 are left open for FINAL.md.
- **Contract checker (LEDGER 100, 101):** rejected 3 (`apply_body`, `api.py:430`, reads the raw body on
  purpose so that no body at all is accepted, as S-7 and S-17 say); 10 (FastAPI adds a default 422
  to every route, and §3.3 now says `openapi.json` is not the source of error codes); 9 (the page's 404-before-422 order is decided in `portal.md` §4.7 and cited at
  `web/routes.py:4-5`); 11 (the uncounted empty sign-in on the page is by design, in
  `login-limit.md` lines 22, 28, 52). Before deciding, each finding was checked against the code at
  `9050e22`, not the 2026-11-28 tree the checker had read.
- **Errors caught in the agent's output:**
  - LEDGER 101 (I caught it): the answers file first said the checker had not read the design docs
    behind 9 and 11; the report says it had not read `portal.md` (9) or checked
    `auth/service.py` (11). Corrected before committing.
  - LEDGER 89 (the agent found and fixed it; I reviewed the fix): the hook's first version split on
    every `&`, which would have blocked `pytest tests/api 2>&1`. Fixed, and that case was added to
    the test.
  - LEDGER 102: the agent added a correction note to D2 that I had not asked for; I read it and
    kept it.

### Teammates' work
- **PR #56, S-19 observability (`3a2ed09`):** read the diff, ran the tests locally, checked CI
  passed before merging. The
  branch had to merge main and renumber its LEDGER entries 89-93 to 93-97 (`6a49815`), and
  LEDGER 97 says `evidence/final/` was not regenerated for S-19 and S-19 had no gap check.
- **PR #58, CODEOWNERS (`3e65ec7`):** read the diff, checked CI passed. The file lists all three of
  us, so any one of the other two can give the required approval on `main`.
- **PR #59, CI deploy key (`9050e22`):** read the diff, checked CI passed. The `record` job now uses
  `contents: read` and pushes scan results with the `SCANRESULTS_DEPLOY_KEY` deploy key, so the
  review rule on `main` still holds for people.
- **Design review (LEDGER 102, 103):** S-3 D2 contradicted D5, which Aditya added on 2026-11-16;
  INV-13 and `ranking.py:85-88` follow D5, so only the doc was wrong. S-9 OQ-4 raised for Aditya.

## 4. Presentation and report

- **Talk:** QA and testing, DevOps/CI, and the fresh-clone check.
- **Report:** the QA, DevOps/CI and fresh-clone sections of `docs/final-report.pdf`.

## Use of AI in this statement

Claude Code (Claude Opus 5.5) wrote the notes in parts 1 to 4 from the repository (commits,
LEDGER entries 89 to 103, file paths and evidence/final/). I checked each note against what I did
and decided, corrected the ones that were wrong, and confirmed the rest.

I confirm that this statement is accurate, and that I can explain any part of the submission I am credited with.

**Signature:** /s/ Abraham Eapen  **Date:** 2026-12-05
