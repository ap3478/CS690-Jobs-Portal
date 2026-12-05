# Reviewer run on S-3 (handout 4d) — Abraham Eapen, 2026-12-04

Run in a Claude Code session opened in the repository root (tests use `.venv/bin/python`; `make install` creates it), so that `.claude/agents/reviewer.md`
and the hook in `.claude/settings.json` are loaded. Start `docker compose up -d db` first (the
tests need the database). Paste everything below the line as the prompt.

---

Use the `reviewer` subagent (`.claude/agents/reviewer.md`) to review a finished backend task.
Follow reviewer.md exactly, including the three report sections (What I checked, Findings, Not
checked). The reviewer never edits files.

Task under review: S-3 "ranked applicants with a minimum flag", built in commit 5237cdb. Review
`git show 5237cdb`, and the same code as it stands at HEAD, against:
- `docs/design/S-3.md`: AC-6, AC-7, AC-8, rules R1 to R6, decisions D1 to D6;
- `docs/backend-design.md`: contract row E7 `GET /postings/{posting_id}/ranked`, the error shape
  in §3.1, and INV-8, INV-11, INV-12, INV-13, INV-14, INV-15;
- `backlog/backlog.md`: the text of AC-6 to AC-8.
The commit predates this milestone's bounded-task prompts. If no prompt in `prompts/` names its
files, say so under check 1 and judge the scope from the commit message and S-3.md.

For check 4, recompute the expected value of every AC-6, AC-7 and AC-8 test in
`tests/test_s3_ranking.py` and `tests/api/test_s3_api.py` from the AC text yourself, and give
one row per test.

Commands to run:
- `.venv/bin/python -m pytest -q tests/test_s3_ranking.py tests/test_s3_rules.py tests/api/test_s3_api.py`
- `.venv/bin/python -m pytest -q` (the whole suite; OCR and live ClamAV skips are expected)
- `git diff --stat final-tests-locked HEAD -- tests/api tests/test_s1_pipeline.py tests/test_s3_ranking.py`
  (if the tag is not present locally, say so and run
  `git log --oneline -- tests/api tests/test_s1_pipeline.py tests/test_s3_ranking.py` instead)

Return the full report. The team member saves it, unedited, as
`evidence/final/reviewer-report-s3.md`.
