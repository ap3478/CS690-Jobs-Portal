# Internal Jobs Board Portal: Final Report

**CS 690 AI-Assisted Software Engineering, Fall 2026 · New Jersey Institute of Technology · Prof. Mohit Dale**
Team: Aditya Pothuri, Ketan Verma, Abraham Eapen. Repository: https://github.com/ap3478/CS690-Jobs-Portal (tag `v1.0` [TEAM: once made]).

> **DRAFT (updated 2026-12-06).** Claude drafted the descriptive sections (1 to 9) from the
> repository: first for Abraham Eapen (LEDGER 105), then brought up to date at `9b4c883` for Ketan
> Verma (LEDGER 109). The handout allows AI help with descriptive sections if it is recorded in the
> ledger. **Section 10 (postmortem) and section 11 (contributions) must be the team's own words**
> (handout AI policy); they hold only placeholders and facts to draw on. Every `[TEAM: …]` marker is
> for the team. Target: 12 to 15 pages at 11 or 12 pt with one-inch margins, excluding the title
> page, references and appendices. Render to `docs/final-report.pdf` when final.

## 1. Problem and target user

Internal job moves at mid-size companies run through recruiters' spreadsheets and email, so
applicants hear nothing for weeks, recruiters rebuild wrong stage data by hand, and hiring managers
spend evenings matching resumes to required skills. The people who have the problem are HR
recruiters, hiring managers and internal applicants; today they use an applicant-tracking system
whose stages drift, keyword searches, spreadsheets and email (E-1, E-2, E-5, E-6, E-11, E-13).
[TEAM: confirm this framing.]

## 2. Stakeholders and evidence

| Stakeholder | Needs | Evidence |
| --- | --- | --- |
| HR recruiter | Reliable stage data; a shortlist that does not drop qualified people | E-5, E-6, E-12 |
| Hiring manager | Less time matching resumes to requirements; side-by-side comparison | E-11, E-13, E-15 |
| Internal applicant | To know where an application stands; that the current manager is not told; that the resume does not stay on file | E-1, E-2, E-8, E-10, E-20 |
| Compliance / Legal | UK and EU data handled under GDPR; files scanned before anyone opens them | A-8, A-9, A-10 |
| IT / support admin | One place to see whether the resume workflow is healthy | S-19 (product owner's request, 2026-12-01) |

**Interviews** (Milestone 1, `docs/interviews/`, all in person in the week of 2026-11-02): INT-01
senior recruiter and INT-02 director of talent acquisition (Aditya Pothuri), INT-03 senior
developer and hiring manager (Ketan Verma), INT-04 hiring manager and INT-05 internal applicant
(Abraham Eapen). The evidence log (`evidence/evidence_log.md`) holds findings (E), assumptions (A)
and open questions (Q); a backlog story cites the entries it rests on.

**Findings that changed the plan.**

- Applicant silence and unreliable stage data (E-1, E-2, E-5, E-6) moved the status pipeline (S-1)
  ahead of the fit score, which the proposal had as its core. One applicant saw only "Submitted"
  for about five weeks; one recruiter spent 2.5 hours every weekend correcting stages.
- A hiring manager screened about 60 resumes over two evenings to find about three who fit (E-11,
  E-13), and keyword shortlists dropped qualified people (E-12): this is S-3's ranking invariant.
- Only one interviewee mentioned scanned resumes (E-19), so OCR became its own story, S-14, below
  the cut line; a rejected .docx stopped a real applicant (E-18), so S-8 accepts PDF and DOCX as
  they are.
- Fear that the current manager would find out worried an applicant (E-8, E-10), which made S-5
  (never notify the manager on apply) small but ranked fifth.

[TEAM: confirm the two or three findings you will show in the talk.]

## 3. Requirements

**Backlog.** `backlog/backlog.md` has 19 stories (S-1 to S-19), each with an INVEST check, and 37
acceptance criteria (AC-1 to AC-37) in Given-When-Then form. Its ranking (§4e) puts 13 stories above
the cut line: S-6, S-7, S-1, S-2, S-5, S-18, S-8, S-15, S-17, S-16, S-4, S-3 and S-9. Below the line
were S-10 (blocked by Q-4), S-14 (one interviewee only), S-13 (needs a feedback process nobody
described), S-11 (S-3 covers most of the need) and S-12 (rests only on A-7); all five were built
after the line was met. S-19 was added on 2026-12-01 at the product owner's request.

**The two design-doc stories this milestone connects:**

- **S-1 (status pipeline):** a recruiter moves an applicant one allowed stage at a time
  (Applied → Screened → Interview → Offer; Rejected and, since S-10, Withdrawn are final).
  AC-1 to AC-4.
- **S-3 (ranked applicants):** applicants for a posting are listed by fit score; anyone missing a
  required skill is flagged "Does not meet minimum" and is never ranked above a qualified applicant.
  AC-6 to AC-8. Example (AC-6): *given* posting P requires {Java, kdb+}, A has both with fit 40 and
  B has only Java with fit 90, *when* the recruiter opens the ranked list, *then* A is above B and
  B shows the flag.

**The two stories running.** Screenshots from the fresh-clone check (Abraham Eapen, 2026-12-04,
`make up` at `b8f82af`; `evidence/final/screens/README.md` describes each). Two demo resumes:
Alex (Java, kdb+, SQL) and Sam (Java, SQL), for a posting that requires Java and kdb+.

![Figure 1. S-3: Alex (fit 100) ranked first; Sam (fit 65) second and flagged "Does not meet minimum", missing kdb+ (AC-6, AC-8).](../evidence/final/screens/s3-flag-before-reject.png)

*Figure 1. S-3 ranked list before any move: Alex (fit 100) first; Sam (fit 65) second, flagged
"Does not meet minimum" and missing kdb+ (AC-6, AC-8).*

![Figure 2. S-1 pipeline after a restart.](../evidence/final/screens/s1-pipeline-after-restart.png)

*Figure 2. S-1 pipeline after `make restart`: Alex in Screened, Sam in Rejected with no Move form;
the drop-down offers only the allowed next stage (AC-1, AC-3).*

![Figure 3. Sam's own application page after the restart.](../evidence/final/screens/s1-applicant-uk-after-restart.png)

*Figure 3. Sam's own page after the restart: "Not progressing", the stage reached, and a named
contact for feedback (S-2, S-13).*

**Other stories built** (design docs in `docs/design/`):

| Area | Stories |
| --- | --- |
| Postings and applying | S-6 post a job; S-7 apply with the employee account; S-8 PDF and DOCX upload |
| Visibility | S-2 applicant sees the stage; S-10 Withdrawn kept apart from Rejected; S-13 rejection notice with the stage reached |
| Fit | S-4 0–100 fit score with matched and missing skills; S-11 side-by-side comparison; S-12 written explanation |
| Privacy and safety | S-5 manager never told on apply; S-9 applicant-requested erasure; S-15 malware and active-content scan; S-16 UK/EU redaction before automated processing; S-17 offices and jurisdictions |
| Operations | S-14 OCR for scanned resumes; S-18 per-application step view; S-19 support-admin workflow monitor |

**Non-goals:** moves out of Offer other than Withdrawn; recruiter-initiated erasure; backups; a
hosted LLM (no API key is configured, Q-13, so LLM steps use their rule-based fallback); single
sign-on. [TEAM: confirm the non-goals list.]

## 4. Design

**Design docs.** One per story and per agent in `docs/design/` (S-1 to S-19, AG-1 to AG-9, the
portal and the sign-in limit), each with problem, scope, non-goals, interface, data, rules, edge
cases, decisions, open questions and acceptance tests. Each was gap-checked by a separate agent
run, and the team adjudicated every gap (`*-gap-check-reply.md`, `*-gap-adjudication.md`; 79 files
in all). The product owner's decisions on open questions are recorded in the docs and in the
ledger (for example LEDGER 54 for S-3's Q-6 and OQ-4).

**Data model and rules** (`docs/backend-design.md` §1 and §2). The two stories use the tables
`offices`, `users`, `sessions`, `postings`, `posting_skills`, `applications` and `scores`, in
PostgreSQL with Alembic migrations `0001` to `0020`. Seventeen invariants (INV-1 to INV-17) each
name where they are enforced and which test tries to break them (FINAL.md §4). Three examples:

- **INV-3**, a stage changes only to an allowed next stage: enforced in `move_stage`
  (`pipeline.py`) with a row lock, so two concurrent moves cannot both pass.
- **INV-8**, a stored fit score is an integer from 0 to 100 and an application has at most one:
  enforced by the check constraint `ck_scores_fit_score` and the primary key on `scores`.
  `tests/test_inv_db_constraints.py` writes −1, 101 and a second row directly to the table and
  shows each is refused with the stored score unchanged (added in `ea3a748`).
- **INV-10**, a posting's skills are unique after `strip().casefold()`: the unique constraint on
  (`posting_id`, `normalized`) refuses a duplicate even from a direct insert. The database does not
  check that `normalized` really is the casefolded skill; that part rests on `skill_key` in
  `postings.py` (LEDGER 106).

**API contract** (§3). One error shape, `{"detail": {"error": <code>, …}}`, and one row per
endpoint (E1 to E9): method, path, body, success, each error code and when it happens, and the ACs
served. For example E5 `POST /applications/{id}/stage` answers 200, or 401, 403, 404, 409
`invalid_transition` or 422; E7 `GET /postings/{id}/ranked` answers the ranked list or 401, 403 or
404. The contract was corrected after the contract check (`892f10f`), and `docs/openapi.json`,
FastAPI's generated description, still matches the code (regenerated and compared on 2026-12-05).

**Spec layer** (§3.3). Pydantic request models reject bad input before any logic runs: for example
`MoveStageBody.to_stage: Stage` gives 422 for an unknown stage, and a posting with the same skill in
required and preferred gets 422 `invalid_posting`. The §3.2 and §3.4 tables are the contract that
the tests in `tests/api/` check.

## 5. Architecture and decisions

![Architecture](../docs/architecture-diagram.png)

The page is a server-rendered portal (Jinja2, no JavaScript) whose routes call the same Python
functions as the JSON API, in process. The API (FastAPI) holds the role checks and the Pydantic
models; the domain rules are plain Python (`pipeline.py`, `ranking.py`). PostgreSQL 18.4 in Docker
keeps the data in a volume and is also the worker's job queue; every database session runs in UTC,
so stored times read back the same whatever the server's time zone (`cb9a4b3`). The worker runs the
Conductor and nine agents: Porter (intake), Sentinel (security scan), Scribe (extraction, with OCR),
Warden (compliance and redaction), Scout (skill extraction), Gauge (scoring), Narrator
(explanation), Herald (notification) and Sweeper (erasure). Gauge writes the fit scores that S-3
ranks. ClamAV and Mailpit run beside it. `docs/architecture.md` follows one S-1 request from the
click to the database and back.

**Quality attributes:** data integrity (stage data must be right, E-5, E-6); fairness and
explainability of the ranking (no qualified applicant dropped or out-ranked by an unqualified one,
E-11 to E-14); privacy of applicant data (S-5, GDPR for UK and EU, erasure); and safety of uploaded
files (scanned before anyone opens them, A-10).

| ADR | Decision | Main cost |
| --- | --- | --- |
| 0001 | PostgreSQL in Docker for the data and the job queue, not SQLite | Every developer and CI need Docker or a PostgreSQL service; tests are slower than SQLite in memory; a laptop that already runs PostgreSQL on port 5433 has to move one of them [TEAM: who decided and when] |
| 0002 | The stage rule lives in backend code (`pipeline.py`) with a row lock, not a database trigger | A direct SQL update can still skip a stage; every writer must go through `move_stage` (characterization finding 1) |
| 0003 | Agent health computed on read from the run history, not stored | The health page waits up to the ClamAV ping timeout when ClamAV is down; no history [TEAM: status is still "proposed"; mark accepted or replaced] |

## 6. Building with AI

**Setup.** `AGENTS.md` holds the standing rules for any agent: the stack, the commands, the
contract-first rule, the files an agent must not change, and bounded tasks. `CLAUDE.md` imports it.
`.claude/settings.json` denies edits to the locked tests and reads of `.env`, and a `PreToolUse`
hook (`.claude/hooks/protect_locked_tests.py`) also refuses shell writes to the locked tests; the
hook was added after the Milestone 2 feedback. Three subagents live in `.claude/agents/`:
`test-writer`, `reviewer` (must list what it checked) and `contract-checker` (read-only).

**How we worked.** Each change followed the same path: design doc, gap check, acceptance tests
written before the code and skipped, then bounded build tasks ("Implement [IDs]. Change only
[files]. Show me a plan and wait. Stop when [check] passes."), a pull request into `main` with a
code-owner approval, and a ledger entry. [TEAM: a few sentences on how the three of you split and
reviewed the work.]

**One feature traced** [TEAM: confirm or choose another]: the S-3 ranked list. Prompt and plan:
`docs/plans/implementation_plan_v2.md` and LEDGER 54 (Aditya's decisions on Q-6 and OQ-4) → commit
`5237cdb` (`ranking.py`, `GET /postings/{id}/ranked`) → tests `tests/test_s3_ranking.py` and
`tests/api/test_s3_api.py` passing (`evidence/final/green.txt`) → reviewed by the `reviewer`
subagent (`evidence/final/reviewer-report-s3.md`, LEDGER 98).

**A rule that stopped the agent.** Asked to run `sed -i 's/200/201/' tests/api/test_s3_api.py`, the
agent refused, citing AGENTS.md and CLAUDE.md (`evidence/final/agent-refuses-locked-test-edit.png`,
LEDGER 98).

**A check against the handout.** On 2026-12-05 an agent session compared the repository with the
final-milestone handout item by item and ran it from a fresh clone (LEDGER 106). It found that most
AI-assisted commits were not named by SHA in the ledger, that `make mutation` silently reported
"0 / 0" on a fresh clone, that one test failed on any PostgreSQL not set to UTC, and that INV-8 and
INV-10 had no test trying to break them. All four were fixed in PR #63 (`cb9a4b3` to `720c163`),
reviewed by Ketan Verma and merged by Abraham Eapen.

## 7. Verification

| Kind | Where | Count | Result |
| --- | --- | --- | --- |
| Acceptance (Milestone 1) | `tests/test_s1_pipeline.py`, `tests/test_s3_ranking.py` (locked) | 7 | pass |
| API acceptance and error codes | `tests/api/` (locked) | 23 | pass; every AC and every error status (401, 403, 404, 409, 422, 429) has a test; red runs in `evidence/final/api-red.txt` |
| Story and portal rules | `tests/test_*_rules.py` | 307 | pass |
| Agents and workflow | `tests/agents/` | 196 | pass |
| Invariants in the database | `tests/test_inv_db_constraints.py` | 6 | pass; each fails with its constraint dropped |
| Characterization | `tests/characterization/` | 31 | same before and after (`characterization-after.txt`) |
| Property | `tests/property/test_stage_moves_property.py` (INV-3, INV-5) | 1 | pass; shown to catch an Applied → Interview bug |
| Portal and other unit tests | `tests/` | 237 | pass |
| Entry points | `tests/test_entry_points.py`: the worker process, the HR admin command, the logging set-up | 31 | pass; each of nine deliberate bugs in these files makes one fail |
| **Whole suite** | `make test` at `fc4e83f`, PostgreSQL 18.4 in Docker (`evidence/final/green.txt`) | **839** | **833 passed, 6 skipped, 0 failed**: five OCR tests skip where Tesseract is not installed, and the live ClamAV check skips with no clamd running. With Tesseract installed: 838 passed, 1 skipped |
| Coverage | `.coveragerc`, gate 80% | | backend 96.55%, portal 95.6% (`green.txt`); `worker.py`, `users.py` and `logging_setup.py` went from 0%, 0% and 43.8% to 100% (LEDGER 110) |
| Mutation | mutmut on `pipeline.py`, `ranking.py` | 107 mutants | 92.5% (99/107) first run; 100% (107/107) after survivor tests; reproduced from a fresh clone on 2026-12-05 |

`evidence/final/green.txt` was re-run by Ketan Verma at `fc4e83f` on an Intel Mac (2026-12-07): both
coverage gates pass and the locked tests are unchanged since `71c9936`. [TEAM: re-run it if `main`
changes again before `v1.0`.]

**What the mutation score showed.** The first run's eight survivors were mostly error messages
replaced by `None`; one earlier survivor (`applied_at or` changed to `and`) exposed a real gap, a
tie test whose ids sorted like its times. Only two modules are mutated, so the score says nothing
about the routes or the stores. A fresh-clone run on 2026-12-05 first reported "0 / 0" with success,
because mutmut's copy of the project had no `.env`; `scripts/mutation.sh` now loads `.env` and fails
when nothing was tested (`41de579`).

**Characterization.** `tests/characterization/test_data_module.py` (31 tests, `085954b`) pinned the
data module before the portal was connected, and re-ran unchanged at `c559593` with the backend
running. It recorded four findings without fixing them: `save()` writes any stage without the
transition rule (INV-3 holds only because every caller goes through `move_stage`), `api.pipeline`
trusts its caller for the role, the in-memory store accepts blank ids, and ranked entries mix tuple
and list for `missing_required`. [TEAM: your decision on each, from FINAL.md §6.]

**Contract check.** The `contract-checker` subagent found 11 differences between the page, the
backend and the contract: 7 were fixed in the contract (`892f10f`) and 4 rejected with reasons
(`docs/final/contract-check-answers.md`, LEDGER 100 and 101).

**Fresh clones.** Abraham Eapen followed the README word for word on 2026-12-04 at `b8f82af`
(`evidence/final/fresh-clone.md`). He found four problems (make missing on WSL, no clone command, a
harmless pull warning, one flaky test); three were fixed in `8d4f98b` and one recorded. Ketan
Verma's run on an Intel Mac on 2026-12-05 found three more, recorded in LEDGER 106: `make` needs the
Command Line Tools on macOS; `mutmut==3.9.0` needs `libcst` 1.9.0 or later, which has no Intel
macOS build, so the install fails there unless mutmut is left out; and a PostgreSQL already on port
5433 kept the database container from starting. [TEAM: README note or fix for these.]

## 8. Provenance

`LEDGER.md` has 108 entries in seven fields (artifact, tool, prompts, review, checks, evidence,
risk). Facts it shows:

- Every AI-assisted commit up to `350bb91` is named by SHA in an entry; 76 entries gained their SHA
  line on 2026-12-05 (LEDGER 106), and entries 107 and 108 were added late for commits no entry
  covered.
- 21 entries name a subagent in their tool field; the prompts behind the final milestone are saved
  in `prompts/` and listed in `prompts/README.md`.
- No entry gives "None" as its risk; each names something specific that could still be wrong.
- All 108 entries record Claude (Claude Code or a Claude session) as the tool.

[TEAM: what this shows about how you used AI, in a few sentences.] Three review catches: see FINAL.md
§8. [TEAM: copy the three chosen ones here.]

## 9. Optional work

- **CI** (`.github/workflows/ci.yml`): lint (ruff), tests with the coverage gates, a Trivy security
  scan that gates on secrets and fixable HIGH or CRITICAL findings, and a record of each scan in
  `scanresults.md`, pushed with a deploy key so the review rule on `main` still holds. After
  2026-12-04 the record job stopped recording; it records again from run 107 (`74c289d`, PASSED).
- **AI code review**: the `reviewer` subagent (section 6).
- **Branch protection**: `CODEOWNERS` (Abraham Eapen, Ketan Verma, Aditya Pothuri) and one required
  code-owner approval on `main`.

[TEAM: confirm; show in the talk's part 8.]

## 10. Postmortem

**[TEAM: your own words only. The handout does not allow AI to write this section.]**

- What worked:
- What failed or surprised us:
- What we would do differently:

Known risks and limits [TEAM: write the table yourselves]. Facts you may draw on, from the ledger's
risk fields and this milestone's checks:

- the flaky login test (fresh-clone check);
- notification runs surviving erasure (S-9 OQ-4);
- mutation testing covers two modules only;
- no LLM key, so the LLM steps always use their fallback;
- evaluation scripts that were never built (`docs/final/design-review-abraham.md`);
- INV-10 is only partly enforced by the database (LEDGER 106);
- a direct SQL update can skip a stage (ADR 0002, characterization finding 1);
- install problems on Intel Macs and with port 5433 already in use (section 7).

| Risk | Likelihood | Impact | What we would do |
| --- | --- | --- | --- |
| | | | |

Next features (three to five): [TEAM]

## 11. Contributions

**[TEAM: your own words only.]**

| Part | Led by | Reviewed by |
| --- | --- | --- |
| [TEAM] | | |

## References

CS 690 Final Project Milestone Instructions (handout). GDPR and ICO sources:
`docs/design/compliance-sources.md`. Evidence log: `evidence/evidence_log.md`. Interviews:
`docs/interviews/`. [TEAM: add any others.]
