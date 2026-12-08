# Final Contribution Statement

| | |
| --- | --- |
| **Member** | Aditya Pothuri (`ap3478`) |
| **Role** | Project Lead, product owner and repository owner |
| **Project** | Internal Jobs Board Portal, CS 690 |
| **Team** | Ketan Verma, Aditya Pothuri, Abraham Eapen |

**In short.** I ran two of the five user interviews, own the repository, and led the build from
2026-11-14 to 2026-11-17. I made the architecture and platform decisions (database, storage, CI
and security, sign-in, portal, observability) and answered the product's open questions. I
directed Claude Code through 58 PRs (#1 to #56, #58 and #59), one plan approval at a time, and reviewed and merged my
teammates' final-milestone PRs.

## A. Work I did myself

**Interviews (Milestone 1).** I ran INT-01 (senior recruiter) and INT-02 (director of talent
acquisition) in person in the week of 2026-11-02, about 30 to 45 minutes each, and typed up my
handwritten notes afterwards (`docs/interviews/INT-01.md`, `INT-02.md`, `participation.md`).

**Repository.** I asked for a separate repository for the whole project, and it moved to
`ap3478/CS690-Jobs-Portal` with its full history (31 commits, tip `bb755b7`; LEDGER 25). I own it
and merged PRs #1 to #55, #57, #60 to #62 and #66. On 2026-12-05 I turned on the ruleset "Require
review on main": one approving review from a code owner, and no force-push or deletion. Only the
CI deploy key may bypass it. `CODEOWNERS` lists all three of us (PR #58).

**Plan.** I reviewed `docs/plans/implementation_plan_v2.md` and had its contradictions with the
design docs fixed before any build (PR #4, LEDGER 29). The plan splits the work into stage agents
run by one small orchestrator, and only the stages that read free text use an LLM.

## B. Decisions I made

### Architecture and platform

| Area | What I decided | Record |
| --- | --- | --- |
| Database | PostgreSQL for everything, tests included (no SQLite or in-memory fallback), hosted in Docker and never installed on the host. I had the README and design docs say so. Plan v2 also uses it as the job queue (`FOR UPDATE SKIP LOCKED`), so there is no Celery, Redis or other broker. I created the local database. | LEDGER 31, 35; ADR 0001 |
| Orchestrator | The Conductor passes each agent's output to the next step, and runs take a plain subject id. The AC tests were written first and skipped until the agents existed. | LEDGER 32 |
| File storage | Local disk only, no cloud storage. The total cap started at 1 GB and I raised it to 2 GiB. Each file is limited to 10 MB (`MAX_UPLOAD_MB`, A-12). | LEDGER 33, 34 |
| CI and security | Trivy runs on every PR for vulnerabilities and secrets. It fails only on HIGH or CRITICAL findings that have a fix. The whole history was scanned once, and every run on `main` is recorded in `scanresults.md`. Fixable findings were fixed first, in a separate PR. I required `acceptedrisk.md` to list each unfixable finding, why it is accepted, and who approved it and when. I approved the 206 findings (92 CVEs) on 2026-11-15 at 21:32 UTC, and later pinned Pillow 13.0.0 after a Trivy finding. | LEDGER 37, 38, 68 |
| Sign-in | Login is required now, and the tests sign in. Only HR creates accounts. Dublin is the EU office. Three failed sign-ins lock an account for 15 minutes, counted per account, and the message says it is locked (A-22). | LEDGER 36, 74 |
| Portal | Server-rendered HTML for all three roles, with our own stylesheet and no HTMX. Recruiters see display names, and managers get a "Hiring for" list (portal D1 to D5). | LEDGER 71, 72 |
| Observability | Storage alerts are emailed to one admin address at 80% and when storage is full, tested locally with Mailpit. App and worker logs go to stderr at `LOG_LEVEL`. I moved monitoring off the recruiter page into a separate IT/support admin pane (`support_admin` role, `GET /admin/workflow-runs`) and approved that contract change in writing. I then asked for agent health (`GET /admin/health`) and approved option A of ADR 0003: health is computed on read from the Conductor's tables, not from a heartbeat table or Prometheus and Grafana. I also approved its default thresholds: a 60-minute window, 5 failures in a row, a 20% failure rate, a 5-minute queue wait and a 2-second ClamAV ping. | LEDGER 44, 47, 75, 93 to 96; ADR 0003 |

### Product (answers to open questions)

| Story | What I decided | Record |
| --- | --- | --- |
| GDPR (S-17, AG-4) | Rules come from official sources (EUR-Lex, legislation.gov.uk, EDPB, ICO). Data is kept 6 months in every region. Art 9 and 10 findings are held for a person's review, and the rest are recorded. Transfers use intra-group SCCs and the IDTA. The privacy contact is `privacy@example.com`. | LEDGER 26, 48 |
| S-7, S-8 | JSON API first, pages later. A second application to the same posting is refused. Any recruiter may download a resume until Q-12 is answered. The latest clean resume counts, at most 5 per person. The DOCX risks checked are macros, ActiveX, OLE and external links. | LEDGER 39, 44 |
| S-3 | Q-6: equal scores are ordered by earliest application. OQ-4: every active application is listed, with unscored ones at the end. | LEDGER 54 |
| S-9 erasure | Erasure works at any stage. The retention trigger is built now. If erasure runs past its limit, the admin is emailed and it keeps retrying. While erasure is pending, the application is hidden and frozen. | LEDGER 56 |
| S-11, S-5, S-12 | Only the assigned manager compares candidates, at Interview and Offer, and the manager's own reports are hidden. All four events send a notification, never to the manager, shown as a list. Explanations come from a template with an optional LLM, at most 60 words, as a workflow step. | LEDGER 58, 60, 63 |
| S-2, S-13 (Q-1) | Applicants see plain-language stage labels. A rejection is visible at once, with the posting's recruiter as the contact. Every move sends a notification. | LEDGER 65; A-19, A-20 |
| S-14 OCR | I approved the OCR dependency and pypdfium2. The pass marks are at least 95% on clean scans and 90% on typical ones, with a 40-megapixel limit. | LEDGER 67 |
| S-10 (Q-4) | Both the applicant and the recruiter may withdraw an application, from any open stage including Offer. Withdrawn is final and is shown with a notice. | LEDGER 69; A-21 |

## C. Work built with AI under my direction

**Tool.** Claude Code, Claude Opus 5.5 (`claude-opus-5-5`). From 2026-11-14 to 2026-11-17 I used it
in my own sessions (LEDGER 28 to 78), and from 2026-11-28 to 2026-12-05 in Claude Code sessions in
our project (LEDGER 79 to 88, 93 to 97). Each LEDGER entry summarizes its prompts. The
final-milestone prompts are in `prompts/final_steps_2_7_prompt.md`, `final_test_writer_prompt.md`
and `final_contract_check_prompt.md`. The admin-pane requests (LEDGER 93 to 97) were not saved in
`prompts/`.

**How I worked.** For each task the agent showed a plan, and I approved it before any file
changed. I approved every removed skip marker and every changed expected test value by name
(LEDGER 40 to 66). I asked for each merge only after CI passed. The test suite grew from 4 passed
(LEDGER 28) to 645 passed, 5 skipped (LEDGER 78), then to 747 passed, 6 skipped, with 93.7%
coverage (LEDGER 96).

| Artifact | Commits / PR | LEDGER |
| --- | --- | --- |
| `AGENTS.md`: drop the Milestone 1 no-database, no-LLM rule; plan v2 review fixes | `e923f38`, `3c1d5c4` (PR #2, #4) | 28, 29 |
| Phase 0: packages, settings and PostgreSQL store, the Conductor, adapters (storage, ClamAV, LLM), 10 MB cap | `e6283f9`, `4839332`, `5241d71`, `28fb4ab`, `e2e7cc3` (PR #6 to #10) | 30 to 34 |
| Docker Compose (db, clamd, migrate, app, worker); accounts, roles and sign-in | `1931201`, `18dbaf4` (PR #11, #12) | 35, 36 |
| Trivy fixes, `acceptedrisk.md`; CI with lint, tests, Trivy and `scanresults.md` | `f478b7c`, `2faa2c5` (PR #13, #14) | 37, 38 |
| S-6, S-7, S-4: design docs, gap checks, AC tests, builds | `faadfd1` to `e663146` (PR #15 to #19) | 39 to 43 |
| S-8 and S-15 upload, Sentinel checks, storage alerts with Mailpit | `7643d0f` to `c922e8c` (PR #20 to #23) | 44 to 47 |
| S-17 jurisdiction and privacy notice; AG-4 Warden | `1fda04e`, `e9d0509`, `3c290e7` (PR #24 to #26) | 48 to 50 |
| AG-5 Scout, AG-6 Gauge, S-3 ranking, S-18 AC-31 and AC-32 | `7bde87b` to `44bd576` (PR #27 to #31) | 51 to 55 |
| S-9 erasure and AG-9 Sweeper; S-11 compare; S-5 and AG-8 Herald | `c24b081` to `3be53f6` (PR #32 to #37) | 56 to 61 |
| Stale status lines; S-12 and AG-7 Narrator; S-2, S-13; S-14 OCR; S-10 Withdrawn | `39adebe` to `a749a3b` (PR #38 to #46) | 62 to 70 |
| S-18 review endpoints and `demo.sh`; portal design and build; sign-in limit | `93af4df` to `68b37d1` (PR #47 to #50) | 71 to 74 |
| Logging, `LOG_LEVEL`; portal fixes from the browser review; records pass | `1a282de` to `9605122` (PR #51 to #54) | 75 to 78 |
| Final milestone steps 2 to 7: agent setup, backend design, ADRs, API tests, characterization, test strength, Run it, evidence | `a48a8b1` to `1e30e72` (PR #55) | 79 to 88 |
| S-19 support admin pane and agent health; ADR 0003 | `0e34d0c` to `6a49815` (PR #56) | 93 to 97 |
| `CODEOWNERS`; CI pushes scan results with a deploy key | `3c023f6`, `b8876c4`, `8c0ac76` (PR #58, #59) | none |

## D. Reviews

### Where I corrected the agent
1. **No front end (LEDGER 71 to 73).** I asked for one command to run the demo, and found that
   the system had no front end. I stopped the session and had the review-approval endpoint built
   first, then the portal.
2. **Monitoring for the wrong audience (LEDGER 94).** The agent's first plan put workflow status
   on the recruiter page. Before any code was written, I moved it to a separate IT/support admin
   pane, so recruiters never see agent internals.
3. **Cloud storage (LEDGER 33).** The plan's storage step allowed cloud storage. I limited it to
   local disk with a cap.
4. **Portal browser check (LEDGER 77).** I asked for a check of every page as each role (31
   screenshots). It found five problems, which were fixed in PR #53. The worst was that saving the
   recruiter's posting page would have cleared the hiring manager. The re-run found nothing.

### Teammates' PRs I reviewed and merged

| PR | Content | What I did |
| --- | --- | --- |
| #57 (`f84fffc`) | Abraham's Milestone 2 feedback fixes, fresh-clone check, screens after restart | Reviewed the S-1 and S-3 evidence screens and the feedback changes, commented, merged |
| #60 (`ba92b0c`) | Reviewer report on S-3 and the lock-hook fix | Approved, merged |
| #61 (`f915f45`) | Contract-check answers | Approved, merged |
| #62 (`350bb91`) | Drafts of `FINAL.md` and the final report | Reviewed Abraham's content, approved, merged |
| #66 (`ad09453`) | Final slides | Approved, merged |

### Open points
- I merged PRs #1 to #55 after CI passed but without a second member's approval, because the
  review rule on `main` only started on 2026-12-05. LEDGER 25 and 28 still say "review pending",
  and LEDGER 79 to 88 say "Team review: pending on the pull request".
- The agent marked its gap-check adjudications "for review by Aditya Pothuri" (LEDGER 39, 44, 48,
  51, 56, 58, 60, 63, 65, 67, 69). Several of these records still say "not yet reviewed".

## E. Presentation

- **Talk:** the agent workflow, the orchestration (the Conductor), and what each agent does.

## How AI was used for this statement

Claude Code (Claude Opus 5.5) wrote the notes in sections A to E from the repository: commits,
PRs and reviews on GitHub, LEDGER entries 25 to 105, the ADRs and the evidence files. I checked
each note against what I did and decided, corrected the ones that were wrong, and confirmed the
rest.

I confirm that this statement is accurate, and that I can explain any part of the submission I am credited with.

**Signature:** /s/ Aditya Pothuri  **Date:** 2026-12-08
