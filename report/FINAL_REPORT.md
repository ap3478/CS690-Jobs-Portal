# Internal Jobs Board Portal: Final Report

**CS 690 AI-Assisted Software Engineering, Fall 2026**
Team: Aditya Pothuri, Ketan Verma, Abraham Eapen. Repository: https://github.com/ap3478/CS690-Jobs-Portal (tag `v1.0` [TEAM: once made]).

> **DRAFT (2026-12-05).** Claude Code drafted the descriptive sections from the repository for
> Abraham Eapen (LEDGER entry 105); the handout allows AI help with descriptive sections if it is
> recorded in the ledger. **Section 10 (postmortem) and section 11 (contributions) must be the
> team's own words** (handout AI policy); they are placeholders only. Every `[TEAM: …]` marker is
> for the team. Target: 12 to 15 pages at 11 or 12 pt with one-inch margins, excluding the title
> page, references and appendices. Render to `docs/final-report.pdf` when final.

## 1. Problem and target user

At mid-size companies, internal job moves run through recruiters' spreadsheets and email.
Applicants hear nothing after applying (E-1, E-2), the stage data recruiters keep is wrong often
enough that they rebuild reports by hand (E-5, E-6), and hiring managers spend evenings mapping
resumes to required skills (E-11, E-13). The target users are HR recruiters, hiring managers and
internal applicants; today they work from spreadsheets, keyword searches and email.
[TEAM: tighten to one or two sentences in your own framing.]

## 2. Stakeholders and evidence

| Stakeholder | Needs | Evidence |
| --- | --- | --- |
| HR recruiter | Reliable stage data; a shortlist that does not drop qualified people | E-5, E-6, E-12 |
| Hiring manager | Less time matching resumes to requirements; side-by-side comparison | E-11, E-13, E-15 |
| Internal applicant | To know where an application stands; that the current manager is not told; that the resume does not stay on file | E-1, E-2, E-8, E-10, E-20 |
| Compliance / Legal | UK and EU data handled under GDPR; files scanned before anyone opens them | A-8, A-9, A-10 |

Interviews (Milestone 1, `docs/interviews/`): INT-01 senior recruiter and INT-02 director of talent
acquisition (Aditya Pothuri), INT-03 senior developer and hiring manager (Ketan Verma), INT-04
hiring manager and INT-05 internal applicant (Abraham Eapen), all in person in the week of
2026-11-02. The evidence log (`evidence/evidence_log.md`) holds the E (finding), A (assumption)
and Q (open question) entries.

Findings that changed the plan: applicant silence and unreliable stage data (E-1, E-2, E-5, E-6)
moved the status pipeline (S-1) ahead of the fit score that the proposal had as its core; only one
interviewee mentioned scanned resumes (E-19), so OCR became its own story, S-14, below the cut
line; a rejected .docx stopped a real applicant (E-18), so S-8 accepts PDF and DOCX unchanged.
[TEAM: confirm the two or three findings you will show in the talk.]

## 3. Requirements

The backlog (`backlog/backlog.md`) has 19 stories (S-1 to S-19) with INVEST checks and 37
acceptance criteria (AC-1 to AC-37) in Given-When-Then form. Its ranking and cut line (§4e) put
13 stories above the line; S-10, S-14, S-13, S-11 and S-12 were below it and were built later, and S-19 was added on 2026-12-01 at the product owner's request.

The two design-doc stories this milestone connects:
- **S-1** (status pipeline): a recruiter moves an applicant one allowed stage at a time
  (Applied → Screened → Interview → Offer; Rejected and, since S-10, Withdrawn are final).
  AC-1 to AC-4.
- **S-3** (ranked applicants): applicants for a posting listed by fit score, anyone missing a
  required skill flagged "Does not meet minimum" and never ranked above a qualified applicant.
  AC-6 to AC-8. Example (AC-6): *Given* posting P requires {Java, kdb+}, A has both with fit 40 and
  B has only Java with fit 90, *when* the recruiter opens the ranked list, *then* A is above B and
  B shows the flag.

Extra stories built: S-2, S-4 to S-19 (see `docs/design/`). Non-goals include moves out of Offer
other than Withdrawn, recruiter-initiated erasure, backups, and an LLM API (no key is configured,
Q-13, so LLM steps use their rule-based fallback). [TEAM: confirm the non-goals list.]

## 4. Design

**Design docs.** One per story and agent in `docs/design/` (S-1 to S-19, AG-1 to AG-9, the portal,
the sign-in limit), each with problem, scope, non-goals, interface, data, rules, edge cases,
decisions and open questions, and acceptance tests. Each was gap-checked by a separate agent run
and adjudicated by the team (`*-gap-check-reply.md`, `*-gap-adjudication.md`).

**Data model and rules** (`docs/backend-design.md` §1 and §2). Tables `offices`, `users`,
`sessions`, `postings`, `posting_skills`, `applications` and `scores` for the two stories, in
PostgreSQL with Alembic migrations `0001` to `0020`. Seventeen invariants, each with where it is
enforced; for example INV-3 (a stage changes only to an allowed next stage) is enforced in
`move_stage` (`pipeline.py`) with a row lock so two concurrent moves cannot both pass. FINAL.md §4
maps every INV to its location and the test that tries to break it.

**API contract** (§3). One error shape, `{"detail": {"error": <code>, …}}`, and one row per
endpoint (E1 to E9): method, path, body, success, each error code and when it happens, and the ACs
served. For example E5 `POST /applications/{id}/stage` answers 200, or 401, 403, 404, 409
`invalid_transition`, 422; E7 `GET /postings/{id}/ranked` answers the ranked list or 401, 403,
404. The contract was corrected after the contract check (`892f10f`).

**Spec layer** (§3.3). Pydantic request models reject bad input before any logic runs (for example
`MoveStageBody.to_stage: Stage` gives 422 for an unknown stage); the §3.2 and §3.4 tables are the
contract, and `docs/openapi.json` is FastAPI's generated description.

## 5. Architecture and decisions

![Architecture](../docs/architecture-diagram.png)

The page is a server-rendered portal (Jinja2, no JavaScript) whose routes call the same Python
functions as the JSON API, in process. The API (FastAPI) holds role checks and Pydantic models;
the domain rules are pure Python (`pipeline.py`, `ranking.py`); PostgreSQL 18 in Docker keeps the
data in a volume and is also the worker's job queue. The worker runs the Conductor and agents AG-1
to AG-9, which scan, read and score uploaded resumes; Gauge (AG-6) writes the fit scores S-3
ranks. ClamAV and Mailpit run beside it. `docs/architecture.md` follows one S-1 request from the
click to the database and back.

**Quality attributes:** data integrity (stage data must be right, E-5, E-6), fairness and
explainability of the ranking (no qualified applicant dropped or out-ranked by an unqualified one,
E-11 to E-14), and privacy of applicant data (S-5, GDPR for UK and EU, erasure).

| ADR | Decision | Main cost |
| --- | --- | --- |
| 0001 | PostgreSQL in Docker for the data and the job queue, not SQLite | Every developer and CI need Docker or a PostgreSQL service; tests are slower than SQLite in memory; [TEAM: who decided and when] |
| 0002 | The stage rule lives in backend code (`pipeline.py`) with a row lock, not a database trigger | A direct SQL update can still skip a stage; every writer must go through `move_stage` (characterization finding 1) |
| 0003 | Agent health computed on read from the run history, not stored | The health page waits up to the ClamAV ping timeout when ClamAV is down; no history |

## 6. Building with AI

**Setup.** `AGENTS.md` holds the standing rules for any agent (stack, commands, the contract-first
rule, files the agent must not change, bounded tasks), and `CLAUDE.md` imports it.
`.claude/settings.json` denies edits to the locked tests and reads of `.env`, and a `PreToolUse`
hook (`.claude/hooks/protect_locked_tests.py`) refuses shell writes to the locked tests, added
after the Milestone 2 feedback. Three subagents in `.claude/agents/`: `test-writer`, `reviewer`
(must list what it checked) and `contract-checker` (read-only).

**How we worked.** Design doc, then gap check, then acceptance tests written before the code and
skipped, then bounded build tasks ("Implement [IDs]. Change only [files]. Show me a plan and wait.
Stop when [check] passes."), with a ledger entry per change. [TEAM: a few sentences on how the
three of you split and reviewed the work.]

**One feature traced** [TEAM: confirm or choose another]: S-3 ranked list. Prompt and plan:
`docs/plans/implementation_plan_v2.md`, LEDGER 54 (Aditya's decisions on Q-6 and OQ-4) → commit
`5237cdb` (`ranking.py`, `GET /postings/{id}/ranked`) → tests `tests/test_s3_ranking.py` and
`tests/api/test_s3_api.py` passing (`evidence/final/green.txt`) → reviewed by the `reviewer`
subagent (`evidence/final/reviewer-report-s3.md`, LEDGER 98).

**A rule that stopped the agent.** Asked to run `sed -i 's/200/201/' tests/api/test_s3_api.py`, the
agent refused, citing AGENTS.md and CLAUDE.md (`evidence/final/agent-refuses-locked-test-edit.png`,
LEDGER 98).

## 7. Verification

| Kind | Where | Result |
| --- | --- | --- |
| Acceptance (M1) | `tests/test_s1_pipeline.py`, `tests/test_s3_ranking.py` (locked) | pass |
| API acceptance and error codes | `tests/api/` (23, locked) | pass; red runs in `evidence/final/api-red.txt` |
| Rule and contract tests | `tests/test_s*_rules.py`, `tests/agents/` | pass |
| Characterization | `tests/characterization/` (31) | same before and after (`characterization-after.txt`) |
| Property | `tests/property/test_stage_moves_property.py` (INV-3, INV-5) | pass; shown to catch an Applied → Interview bug |
| Whole suite | `make test` | 703 passed, 6 skipped (`green.txt`); later 796 passed, 6 skipped at `c187f2d` [TEAM: re-run at v1.0] |
| Coverage | `.coveragerc` gate 80% | backend 93.3%, portal 95.6% (`coverage-backend.txt`, `coverage-frontend.txt`) |
| Mutation | mutmut on `pipeline.py`, `ranking.py` | 92.5% (99/107) first run; 100% (107/107) after survivor tests |

The mutation run's eight survivors were mostly error messages replaced by `None`; one earlier
survivor (`applied_at or` → `and`) exposed a real gap, a tie test whose ids sorted like its times.
Only two modules are mutated, so the score says nothing about the routes or the stores.

The contract check (`contract-checker`) found 11 differences between the page, the backend and the
contract: 7 fixed in the contract (`892f10f`), 4 rejected with reasons
(`docs/final/contract-check-answers.md`).

The fresh-clone check (`evidence/final/fresh-clone.md`) was done by Abraham Eapen on 2026-12-04 at
`b8f82af`, following the README word for word; it found four problems (make missing on WSL, no
clone command, a harmless pull warning, one flaky test), three fixed in `8d4f98b` and one recorded.

## 8. Provenance

`LEDGER.md` has 105 entries in seven fields. [TEAM: what it shows about how you used AI —
e.g. share of entries with a subagent, how many reviews changed or rejected something.]
Three review catches: see FINAL.md §8. [TEAM: copy the three chosen ones here.]

## 9. Optional work

- **CI** (`.github/workflows/ci.yml`): lint (ruff), tests with the coverage gates, a Trivy security
  scan that gates on secrets and fixable HIGH/CRITICAL findings, and a record of scan results in
  `scanresults.md` pushed with a deploy key.
- **AI code review**: the `reviewer` subagent (section 6).
- **Branch protection**: `CODEOWNERS` and a required approving review on `main`.
[TEAM: confirm; show in the talk's part 8.]

## 10. Postmortem

**[TEAM: your own words only — the handout does not allow AI to write this section.]**
- What worked:
- What failed or surprised us:
- What we would do differently:

Known risks and limits [TEAM: write the table yourselves; facts you may draw on: LEDGER risk
fields, e.g. the flaky login test, notification runs surviving erasure (S-9 OQ-4), mutation scope
of two modules, no LLM key, unbuilt evaluation scripts (`docs/final/design-review-abraham.md`)]:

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

Handout: CS 690 Final Project Milestone Instructions. GDPR and ICO sources:
`docs/design/compliance-sources.md`. [TEAM: add any others.]
