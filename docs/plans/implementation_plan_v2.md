# Internal Jobs Board Portal: final implementation plan (v2, agent workflow)

Prepared 2026-11-14 for the CS 690 team (Ketan Verma, Aditya Pothuri, Abraham Eapen).
Inputs: `CS690 - Project_Proposal.pdf` and the repository at commit `bb755b7` (end of Milestone 1), first published as `ap3478/CS690-Project` and now continued in `ap3478/CS690-Jobs-Portal`.

**What changed in v2.** The app is now a modular workflow. Each stage of handling an application (intake, security scan, text extraction, compliance check, skill extraction, scoring, notification, erasure) is its own **stage agent** with a typed input and output contract, and an **orchestrator** runs them in order, records every step, and handles retries and failures. Two stages are new: a **security scan** of uploaded files and a **compliance (GDPR/PII) check**. The compliance check applies UK GDPR or EU GDPR rules to UK and EU/EEA candidates and a lighter baseline to everyone else (§4.2). Only the stages that read free text use an LLM. The fit score, ranking, pipeline rules and erasure stay deterministic code so they can be tested exactly.

This plan keeps the repo's working method: a design doc per story, acceptance tests before code, one bounded agent task per acceptance criterion, a ledger entry per change, and "stop and ask" for every open question.

---

## 1. Where things stand

| Area | State at `bb755b7` (end of Milestone 1) | Now (after the v2 redesign docs) |
| --- | --- | --- |
| Requirements | 14 stories (S-1 to S-14), 20 acceptance criteria (AC-1 to AC-20), ranked with a cut line after S-9. Evidence log has 24 E, 7 A and 9 Q entries. | 18 stories (S-15 to S-18 added), 34 ACs (AC-21 to AC-34 added), cut line after S-9 at rank 13. Evidence log has 24 E, 11 A and 15 Q entries. |
| Design docs | S-1 (status pipeline) and S-3 (ranked list) written and gap-checked. | Also S-8, S-9, `architecture.md`, AG-1 to AG-9 and `compliance-sources.md`. Still missing: S-2, S-4, S-5, S-6, S-7. |
| Code | `src/jobsboard/pipeline.py` and `api.py`: S-1 with three endpoints and an in-memory store. No auth, database, files, UI, or workflow. | Unchanged. |
| Tests | 4 passing (AC-1 to AC-4), 3 skipped (AC-6 to AC-8). 13 ACs have no test yet. | Unchanged; 27 ACs have no test yet. |
| Process | `AGENTS.md`, `LEDGER.md` (24 entries), `prompts/`, `traceability/traceability.csv`. No CI yet. | `LEDGER.md` has 28 entries; `AGENTS.md` no longer forbids databases and LLM calls. No CI yet. |

Scope changes already recorded in `docs/proposal_followup.md` stay: OCR (S-14) and the LLM explanation (S-12) are below the cut line, the erasure limit is the setting `ERASURE_MAX_MINUTES`, and the status pipeline comes before the fit score. The two new stages (security scan and compliance check), the offices model and the workflow are recorded there too (the "final submission" table).

## 2. Goals for the final submission

| Proposal scope item | Stories | Agents involved | Done when |
| --- | --- | --- | --- |
| 1. Post a job (survives restart) | S-6 | (portal, no agent) | AC-11, AC-12 pass against PostgreSQL, with a real restart test |
| 2. Apply with documents | S-7, S-8 (S-14 stretch) | Intake, Security scan, Extraction | AC-13, AC-14 pass; 100-file upload measure passes |
| 3. Fit score | S-4 (S-12 stretch) | Skill extraction, Scoring (Explanation) | AC-9 passes; scoring unit tests pass with the LLM mocked |
| 4. Ranked list and status pipeline | S-3, S-1, S-2 | Scoring, Notification | AC-1 to AC-8 pass; end-to-end walkthrough recorded |
| 5. Right to erasure | S-9 | Erasure, Compliance | AC-15 and AC-34 pass, plus the "no rows, no objects left" test |
| (interviews) Manager not told on apply | S-5 | Notification | AC-10 passes |
| (new scope) Security scan | S-15 | Security scan | AC-21 to AC-23 pass; the scan check in §7 passes |
| (new scope) UK/EU compliance | S-16 | Compliance | AC-24 to AC-27 pass; the compliance check in §7 passes |
| (new scope) Offices and jurisdiction | S-17 | Compliance | AC-28 to AC-30 pass; the jurisdiction tests in §7 pass |
| (new scope) Workflow visibility | S-18 | Orchestrator | AC-31 to AC-33 pass |

Both **success measures** from proposal §4 are run by a script and reported:

- **Upload reliability:** 100 of 100 files (PDF and DOCX, up to `MAX_UPLOAD_MB`) are byte-identical by SHA-256 after a server restart. The proposal also named JPEG, but AG-1 refuses images until S-14 (OCR) is built, which is below the cut line; JPEG files join the measure only if S-14 ships. This narrowing is recorded in `docs/proposal_followup.md`.
- **Scoring accuracy:** on 10 postings × 10 resumes, the system's top 5 contains at least 4 of the recruiter's top 5 for at least 8 of 10 postings.

The proposal's non-goals still apply: no SSO, no automatic rejection by any agent, no HRIS sync, and English documents only.

## 3. Architecture: a stage-agent workflow

### 3.1 What "agent" means here

A **stage agent** is a self-contained module that does one job in the workflow. Each one:

- takes a typed input and returns a typed output (Pydantic models), and never reaches into another agent's tables or code;
- is **idempotent**: running it twice on the same input gives the same result and no duplicate side effects, so the orchestrator can safely retry it;
- returns one of `ok`, `retry` (temporary failure), `reject` (the input is unacceptable, for example malware), or `needs_review` (a person must look);
- writes nothing to the audit log itself. The orchestrator records each step.

Some agents call an LLM and most do not. "Agent" here means an independent, swappable stage with a contract. It does not mean that every stage is AI. That keeps the parts the proposal promises to test (scoring, ranking, state machine, erasure) as exact, repeatable code (proposal §5 Check 2).

### 3.2 The workflows

There are three workflows. Each is a list of steps the orchestrator runs.

**A. Document workflow** (runs once for each uploaded file):

```
 upload ─▶ [1 Intake] ─▶ [2 Security scan] ─▶ [3 Extraction] ─▶ [4 Compliance] ─▶ [5 Skill extraction] ─▶ [6 Scoring] ─▶ [8 Notification]
            determ.        determ.              determ.(+OCR)     rules (+LLM opt.)   LLM or rules          determ.          determ.
                                                                                                          │
                                                                                                          └▶ [7 Explanation] (LLM, stretch)
```

**B. Posting-change workflow** (a recruiter edits a posting's skills): re-run steps 5 and 6 for every application on that posting. Stored text is reused, and the scan and extraction steps are not repeated.

**C. Erasure workflow** (an applicant asks for deletion, or a retention deadline passes): [9 Erasure] followed by an audit record.

The **status pipeline (S-1)** is not an agent. A recruiter's move is a direct, synchronous call to the S-1 rules, because it must answer 200 or 409 at once. A successful move then starts a one-step workflow, [8 Notification], so the applicant sees the change (S-2).

### 3.3 Overall diagram

```
                        ┌──────────────────────── FastAPI app (portal) ────────────────────────┐
 Browser ─────────────▶ │ Web UI (Jinja2 + HTMX) · JSON API · auth & roles · postings · S-1 rules │
 recruiter / applicant  └──────────────┬───────────────────────────────────────────┬───────────┘
 / hiring manager                      │ start workflow                             │ read results
                                       ▼                                            │
                         ┌──────────── Orchestrator ─────────────┐                  │
                         │ workflow definitions · step runner      │                 │
                         │ retries/backoff · dead letter · audit   │                 │
                         └───┬───────────────────────────────┬────┘                  │
                             │ claims jobs from              │ records every step    │
                             ▼                               ▼                       │
                   PostgreSQL job table              workflow_runs / steps           │
                   (SELECT … FOR UPDATE SKIP LOCKED)                                 │
                             │                                                       │
     ┌────────┬───────────┬──┴────────┬────────────┬───────────┬──────────┬─────────┴──┬──────────┐
     ▼        ▼           ▼           ▼            ▼           ▼          ▼            ▼          ▼
  Intake  Security    Extraction  Compliance   Skill        Scoring  Explanation  Notification  Erasure
          scan        (+OCR)      (PII/GDPR)   extraction            (stretch)
     │        │ ClamAV     │ Tesseract  │ LLM opt.  │ LLM / rules                                 │
     ▼        ▼            ▼            ▼           ▼                                             ▼
  Local disk storage: quarantine/ → clean/            LLM API (only behind the 2–3 LLM agents)    DB + storage
```

### 3.4 Orchestrator design

Kept small on purpose. There is no Celery, Temporal, Airflow or message broker. PostgreSQL is the queue.

- **Tables.** `workflow_runs` (id, kind, subject id, status, started/finished), `workflow_steps` (run id, step name, attempt, status, input hash, output JSON, error, timings), `jobs` (next step to run, `run_after`, `attempts`, `locked_by`, `locked_until`).
- **Worker.** One or more worker processes (`python -m jobsboard.worker`) loop: claim a due job with `SELECT … FOR UPDATE SKIP LOCKED`, run the agent, save the step, queue the next step. In tests the same runner runs inline, synchronously, so tests need no worker.
- **Workflow definitions** are plain data, for example `DOCUMENT_WORKFLOW = [intake, security_scan, extraction, compliance, skill_extraction, scoring, notification]`. Adding or removing a stage is a one-line change, and that is the modularity the redesign is for.
- **Retries.** A `retry` result gets up to 3 attempts with exponential backoff (for example 10 s, 60 s, 5 min). After the last attempt the run goes to `failed`, which is the dead letter.
- **Rejections and reviews.** `reject` stops the run, and the reason is shown to the applicant and the recruiter (for example "file refused: failed security scan"). `needs_review` pauses the run. The recruiter sees a "needs review" badge and can approve the run (it continues) or refuse it (it stops).
- **Idempotency.** Each step's key is (run id, step name). If the output already exists, the step is skipped. Agents write with upserts.
- **Erasure safety.** Before every step, the orchestrator checks that the subject still exists. If it was erased, the run is cancelled, so no agent can bring erased data back.
- **Visibility.** There is a recruiter-only "Workflow" page for each application that shows each step's status, attempts and errors. It is also useful for the demo and the report.

### 3.5 Stack

| Concern | Choice | Why |
| --- | --- | --- |
| Web framework | FastAPI (already in use) | Keeps M1 code and tests. |
| UI | Jinja2 templates + HTMX | One language, no frontend build. (2026-11-16: built without HTMX, plain forms only; `docs/design/portal.md` D1.) |
| Database | PostgreSQL 18 via SQLAlchemy 2.0 + Alembic, **hosted in Docker** (Compose service `db`, never installed on the host) | Named in the proposal. It also serves as the job queue. |
| Workflow | Own small orchestrator (§3.4) | A few hundred lines that the team can test fully. A framework would be more to learn than to write. |
| Agent contracts | Pydantic models | Typed handoffs, and the LLM output is checked against a schema (proposal §5). |
| File storage | `Storage` interface over **local disk only** (tests, development and deployment; no cloud storage, decided 2026-11-15), capped at 2 GiB in total (`JOBSBOARD_STORAGE_MAX_BYTES`); `uploads/`, `quarantine/` and `clean/` areas | Files are not readable by later stages until scanned. The cap keeps the disk from filling; the 100-file upload measure (about 1 GB) fits within it. |
| Malware scan | ClamAV (`clamd` Docker container, `clamav/clamav-debian` for arm64 and amd64) via the `clamd` package, plus structural checks | Free, local, no file leaves the system. |
| PDF / DOCX text | `pypdf`, `python-docx` | Pure Python. |
| OCR (stretch) | Tesseract via `pytesseract` | Named in the proposal. |
| PII detection | Regex and keyword rules first; optional Microsoft Presidio or an LLM classifier later | The rules are testable. Heavier tools only if needed. |
| LLM | Claude or OpenAI, behind an `LLMClient` interface; mocked in CI | Named in the proposal. |
| Auth | Email + password (argon2), session cookie; roles Recruiter, Applicant, HiringManager | Proposal non-goal: no SSO. |
| Deploy | Docker Compose (`compose.yaml`: db, clamd, migrate, app, worker); the database runs in Docker in development, tests and deployment | One setup everywhere. |
| CI | GitHub Actions: `ruff`, `pytest` with PostgreSQL and ClamAV services | "CI runs on each pull request" (proposal). |

New dependencies need a team OK under `AGENTS.md`. Pin exact versions.

### 3.6 Code layout

```
src/jobsboard/
  portal/          FastAPI routers + templates: auth, postings, applications, pipeline UI,
                   ranked view, workflow view, erasure request
  domain/          pure logic, no I/O: pipeline.py (S-1, existing), ranking.py (S-3),
                   scoring.py (S-4), skills.py (normalization, synonyms), labels.py
  orchestrator/    workflows.py (definitions), runner.py, queue.py, models.py (run/step/job)
  agents/
    base.py        Agent protocol, AgentResult(status, output, reason), contracts
    intake.py  security_scan.py  extraction.py  compliance.py
    skill_extraction.py  scoring.py  explanation.py  notification.py  erasure.py
  adapters/        storage.py (local disk, 2 GiB cap), clamav.py, llm.py, context.py (all swappable,
                   faked in tests); ocr.py with S-14 (stretch)
  db/              SQLAlchemy models, repositories, Alembic migrations
  compliance/      profiles.py (UK, EU, OTHER), jurisdiction.py (country → jurisdiction, stricter-of rule)
  settings.py      ERASURE_MAX_MINUTES, RETENTION_DAYS_UK/_EU/_OTHER, DATA_REGION, APPLICANT_STAGE_LABELS,
                   EXPLANATION_MAX_WORDS, MAX_UPLOAD_MB, LLM provider/model, feature flags
  worker.py        worker entry point
eval/              upload_reliability.py, scoring_accuracy.py, extraction_accuracy.py,
                   scan_check.py, data/
tests/             existing tests unchanged; per-agent contract tests; workflow tests; AC tests
```

The existing `pipeline.py` keeps its public names, so the M1 tests pass unchanged after storage moves to PostgreSQL.

### 3.7 Data model

| Table | Key columns | Notes |
| --- | --- | --- |
| `users` | id, email, password_hash, display_name, role, manager_id, office_id | `manager_id` lets S-5 prove that the manager is not notified. The office's country decides the compliance jurisdiction (§4.2). |
| `offices` | id, name, country, legal_entity, jurisdiction, transfer_basis | US HQ plus UK and EU offices (§4.2). |
| `postings`, `posting_skills` | title, description, level, location, office_id, status; skill, normalized, kind | S-6. The office's country feeds the stricter-of jurisdiction rule. |
| `applications` | id, posting_id, applicant_id, stage, jurisdiction (UK/EU/OTHER), compliance_profile_version, notice_ack_at, lawful_basis, llm_allowed, retention_until, created/updated | Jurisdiction is frozen at apply time and never lowered. |
| `documents` | id, application_id, filename, content_type, size, sha256, storage_key, scan_status, scan_engine_version, extracted_text, redacted_text, extraction_method | `redacted_text` is what LLM agents see. |
| `compliance_findings` | document_id, kind (e.g. date_of_birth, photo, health), action (redacted / flagged), reviewed_by | No raw values stored. |
| `application_skills` | application_id, skill, normalized, source | Output of skill extraction. |
| `scores` | application_id, fit_score, matched/missing required and preferred, meets_minimum, scorer_version, explanation | Output of scoring. |
| `notifications` | id, user_id, kind, body, created_at | Output of notification. |
| `workflow_runs`, `workflow_steps`, `jobs` | see §3.4 | Orchestrator. |
| `erasure_requests` | id, subject_hash, requested_at, deadline_at, completed_at, status | Survives erasure. Only a salted hash. |
| `audit_log` | id, at, actor, action, subject_hash, details (no personal data) | The "anonymized audit record". |

Applicant data uses `ON DELETE CASCADE`, so erasure is one transaction plus deletes in storage. Workflow step outputs that hold personal data (extracted text, skills) cascade with the application.

## 4. The stage agents

Each agent gets a short design doc (`docs/design/AG-n.md`, same nine sections) and **contract tests**. The tests feed fixed inputs to the agent with its adapters faked and check the output, the status, and that a second run changes nothing.

| # | Agent | Uses an LLM? | Input → output | Fails with | Owner |
| --- | --- | --- | --- | --- | --- |
| 1 | **Intake** | No | upload stream, application id → `StoredFile{key in quarantine/, sha256, size, detected_type}` | `reject`: wrong type by magic bytes, over `MAX_UPLOAD_MB`, empty, encrypted PDF | Abraham |
| 2 | **Security scan** | No | `StoredFile` → `ScanResult{clean, engine_version}`; moves file to `clean/` | `reject`: ClamAV hit, DOCX with macros (`vbaProject.bin`), PDF with JavaScript/launch actions, zip-bomb ratio; `retry`: clamd unavailable | Abraham |
| 3 | **Extraction** | No | clean file → `ExtractedText{text, method, pages}` | `needs_review`: no text found (and OCR off); `retry`: OCR timeout | Abraham |
| 4 | **Compliance** | Rules; LLM classifier optional (stretch) | text + application (with frozen jurisdiction) → `ComplianceResult{jurisdiction, redacted_text, findings[], retention_until, llm_allowed}` | `reject`: no notice acknowledgement; `needs_review`: special-category data found, per the UK/EU/baseline profile (§4.2) | Aditya |
| 5 | **Skill extraction** | **Yes** (or rules) | redacted text + posting skills → `Skills{skills[], source}` | `retry`: LLM timeout or bad JSON (once, AG-5 R3); then it falls back to rules, so it is never stuck on the LLM | Ketan |
| 6 | **Scoring** | No | skills + posting → `Score{fit_score, matched/missing, meets_minimum}`; refreshes the ranked list | none expected; a bug fails the run | Ketan |
| 7 | **Explanation** (stretch, S-12) | **Yes** | score lists → `Explanation{text ≤ EXPLANATION_MAX_WORDS}` | output naming a skill not in the lists is dropped; it never blocks the run | Ketan |
| 8 | **Notification** | No | event (stage changed, file refused, erasure done) → `notifications` rows | enforces S-5: never notifies `manager_id` on apply | Aditya |
| 9 | **Erasure** | No | subject id → `ErasureReport{rows_deleted, objects_deleted}` + audit row | `retry` on storage error until done or past `ERASURE_MAX_MINUTES`, then it alerts | Abraham |

### 4.1 Rules that keep the AI parts safe

- **No agent decides an outcome.** Agents rank, flag, redact or refuse a file. Only a recruiter moves an applicant's stage (proposal non-goal; EU GDPR Art 22(1) and UK GDPR Arts 22A–22C on solely automated decisions, see AG-4 R9).
- **LLM agents get redacted text only** (output of agent 4), with names, emails, phones, addresses and dates of birth removed. This is data minimization, and it means less personal data is sent to the LLM vendor.
- **LLM output is checked.** It must match a schema, and every extracted skill must appear in the resume text (or be a known synonym once Q-9 allows it). Ungrounded skills are dropped.
- **Deterministic fallbacks.** Skill extraction falls back to rules, and explanation is optional, so an LLM outage never stops a recruiter.
- **LLM calls are mocked in CI.** One optional live test runs by hand. Cache by (document hash, posting skills, prompt version), and delete the cache with the application.

### 4.2 Compliance agent in more detail (answers "who checks GDPR?")

> **Corrected 2026-11-15.** The rules below were checked against official texts. The authoritative, cited version is `docs/design/AG-4.md` with sources in `docs/design/compliance-sources.md`. Main corrections: the UK replaced Art 22 with Arts 22A–22D (in force 5.2.2026); age, photo and marital-status redaction is a company choice under data minimisation, not Art 9; the notice must cover the Art 13 contents; erasure law says "without undue delay" (ICO: at the latest one month), so `ERASURE_MAX_MINUTES` is a product promise; UK special-category processing needs a DPA 2018 Sch 1 condition and an appropriate policy document; a legitimate interests assessment, DPIA and processor contracts are pre-launch steps.

The compliance agent applies **UK GDPR** (with the Data Protection Act 2018) or **EU GDPR** to candidates in the UK or the EU/EEA, and a lighter **baseline** profile to everyone else. The rules live in configuration as one profile per jurisdiction, not as `if` statements spread through the code.

#### Which jurisdiction applies

- **Source of truth: the employee's office.** Each employee belongs to an office (`users.office_id`), and each office has a country and a legal entity. `work_country` is read from the office, which HR or the seed data sets. The system does not guess from IP address or from the resume text, because both are unreliable and the resume text is personal data.
- **Mapping:** `GB` → `UK`; the 27 EU countries plus Iceland, Liechtenstein and Norway (the EEA applies GDPR) → `EU`; any other country → `OTHER`.
- **Take the stricter of two:** the candidate's office country and the country of the office that owns the posting. A US employee applying for a London role is handled under `UK`. (Order of strictness: `EU` = `UK` > `OTHER`. If one side is UK and the other EU, the posting's jurisdiction wins.)
- **Unknown or missing country → treat as `EU`.** It fails safe.
- **Frozen at apply time.** `applications.jurisdiction` and `compliance_profile_version` are saved when the application is made. If the employee later moves country, protection is never lowered for data already collected. It can only be raised.
- **Company setup (decided 2026-11-15; logged as A-8):** a global company with headquarters in the US and offices in the UK and the EU. This is why the rules depend on jurisdiction rather than applying the strict profile to everyone. UK and EU GDPR cover processing done in the context of the UK or EU offices: their employees, and roles posted by those offices. A US employee applying to a US role is handled by the US headquarters and is not covered, so they get `OTHER`. The UK and EU offices are each a separate legal entity, so the candidate's local entity is the controller for UK/EU candidates (the plan treats HQ as a processor or joint controller, see below).

#### The three profiles

| Rule | `UK` (UK GDPR + DPA 2018) | `EU` (EU GDPR) | `OTHER` (baseline) |
| --- | --- | --- | --- |
| Lawful basis | Recorded as **legitimate interests** for internal recruitment, with a privacy notice the applicant must acknowledge. Consent is not the basis, because employee consent is rarely "freely given" in the employer relationship. | Same as UK | Privacy notice acknowledged |
| Missing notice acknowledgement | `reject` | `reject` | `reject` (same form, so it costs nothing) |
| Redact direct identifiers before any LLM call | Yes | Yes | Yes (cheap, and limits what the LLM vendor sees) |
| Special-category data (Art. 9: health, religion, ethnicity, union membership, sex life or orientation, biometrics) and criminal-offence data (Art. 10) | Redacted from all derived text and flagged `needs_review`; never stored in skills or scores | Same as UK | Flagged only, never used in scoring |
| Age or date of birth, photo, marital status | Redacted and flagged | Redacted and flagged | Redacted |
| Retention after the posting closes | `RETENTION_DAYS_UK` (value open) | `RETENTION_DAYS_EU` (value open) | `RETENTION_DAYS_OTHER` (company policy, value open) |
| Erasure on request | Within `ERASURE_MAX_MINUTES` | Within `ERASURE_MAX_MINUTES` | Within `ERASURE_MAX_MINUTES` (the proposal promises erasure to every applicant, so this is not cut back) |
| LLM processing | Only redacted text, and only to an LLM provider marked `uk_eu_approved` in settings (one with a data processing agreement and a transfer mechanism). If none is set, skill extraction uses the **rules** extractor. | Same, with EU transfer rules | Any configured provider, still redacted |
| Notice about automated processing (transparency; EU Art 22, UK Arts 22A–22D, see AG-4 R3 and R9) | Shown: "skills are extracted automatically; a recruiter makes every decision" | Shown | Shown (same text) |
| Right of access (export my data) | **Stretch:** "Download my data" as JSON | Stretch, same | Not offered |
| Audit record labels | `jurisdiction=UK` | `jurisdiction=EU` | `jurisdiction=OTHER` |

UK and EU rules are the same in this project today but stay as **separate profiles**, because UK law has been moving away from EU GDPR since Brexit. Each has its own transfer rules (the UK IDTA/Addendum versus EU SCCs) and its own regulator (the ICO versus the national DPAs). A change on one side is then a config change, not a code change. The team should check current UK guidance before the final report rather than rely on this plan.

#### What the compliance agent does, step by step

1. Load the application's frozen `jurisdiction` and its profile.
2. Check that the notice acknowledgement exists; if not, `reject`.
3. Redact direct identifiers (name, email, phone, address, date of birth, national ID numbers) into `redacted_text`.
4. Find special-category and risky data with keyword and regex rules. Redact or flag it according to the profile, and write `compliance_findings` (the kind only, never the value).
5. Set `retention_until` = posting close date + the profile's retention days.
6. Set the `llm_allowed` flag the skill-extraction agent reads (for UK/EU, false when no approved provider is configured).
7. Return `needs_review` if anything was flagged that the profile says a person must see; otherwise `ok`.

#### What the UK and EU offices mean in practice

- **Offices in the data model.** A new `offices` table (id, name, country, legal_entity, jurisdiction). Postings belong to an office (`postings.office_id`) instead of a free-text country, and employees belong to an office. The seed data has at least one US, one UK (London) and one EU (for example Dublin or Berlin) office.
- **Postings in UK and EU offices** are handled under that office's profile for every applicant, including US employees applying across borders. The privacy notice shown on apply names the legal entity of the office that owns the posting.
- **Transfers to the US headquarters.** The app is run by US HQ, so a UK or EU candidate's data is transferred to the US when it is stored in the US, viewed by a US recruiter or hiring manager, or sent to a US LLM provider. The plan handles this in three ways:
  1. **Where data is stored.** The setting `DATA_REGION` picks the database and blob region. The plan's default is a single **EU region** for every applicant (one database, simple to run). US staff then reach it remotely, which still counts as a transfer, so step 2 is still needed. Splitting storage by region is out of scope.
  2. **Transfer basis, recorded, not built.** The company needs a legal basis for EU→US and UK→US transfers. That could be the EU-US Data Privacy Framework and its UK Extension if HQ is certified, or else an intra-group agreement using EU SCCs and the UK IDTA or Addendum. The app records which basis applies per office in `offices.transfer_basis` and shows it in the privacy notice. The plan does not judge which basis is valid; that is for the report to note and for real Legal to decide. The team should check the current status of these mechanisms before the report.
  3. **Who can see what.** A recruiter or hiring manager outside the candidate's jurisdiction sees the ranked list and the redacted resume text by default. Whether they may also open the original file before the candidate reaches Interview is open (Q-12). The proposed default is no, so less personal data crosses the border during screening (it also helps S-5), but nothing that depends on it is built or tested until Q-12 is answered.
- **LLM provider.** For UK/EU candidates, `uk_eu_approved` providers must have a data processing agreement and process in a region or under a transfer basis the company accepts. With none configured, UK/EU candidates are scored by the rules extractor (as above).
- **Works councils (EU offices).** In some EU countries (for example Germany), an employee works council has a say in introducing HR tools that monitor or assess employees. The plan only names this as a rollout risk; it changes no code.
- **Erasure across entities.** An erasure request from a UK/EU candidate removes the data everywhere, including any copy HQ users opened (the app keeps no separate copies, so one erasure covers all). The audit record names the office's legal entity.

#### Effect on other stages

- **Skill extraction (agent 5)** reads only `redacted_text` and obeys `llm_allowed`, so UK/EU candidates may be scored by the rules extractor. The scoring accuracy measure must therefore report results per extractor, so the team can see whether UK/EU candidates are disadvantaged.
- **Erasure (agent 9)** works the same for everyone. The audit row records the jurisdiction and the time taken, so the report can show UK/EU erasures met the limit.
- **Retention job** reads `retention_until` per application, so different jurisdictions expire at different times without special code.

Out of scope, stated in the report: a real data processing agreement and transfer assessment for the LLM vendor, where the database host physically sits, database backups, a full DPIA, and legal review. A real deployment needs all of these. The course project builds the hooks (profiles, flags, settings) and names the limits.

### 4.3 Portal pieces (not agents)

- **Auth and roles:** register/login, seed data with manager links (A-4).
- **S-6 postings:** form, board page with level and location; AC-11, AC-12 with a subprocess restart test.
- **S-7 apply:** one click from a posting with the employee's account; the privacy notice for the applicant's jurisdiction must be acknowledged; AC-13.
- **S-1 pipeline page:** a column per stage with buttons only for allowed moves; add the missing 404 and R5 tests.
- **S-3 ranked view:** reads `scores` and calls `rank_applicants`; un-skip AC-6 to AC-8.
- **S-2 "My applications":** shows `APPLICANT_STAGE_LABELS[stage]` and notifications; AC-5.
- **S-9 "Delete my data":** starts workflow C; AC-15.

### 4.4 Fit score (unchanged, deterministic)

- `required_part = matched_required / |required|` (1.0 if none); `preferred_part` likewise.
- `fit_score = round(100 × (W_REQ × required_part + W_PREF × preferred_part))`. Start with weights 0.7 and 0.3, logged as a new A entry, and tune them on a separate tuning set.
- Ranking follows `docs/design/S-3.md` exactly: anyone missing a required skill is flagged and never placed above someone who meets the minimum.

## 5. Milestones

The course deadlines aren't in the repo, so these are relative weeks from 2026-11-16. Map them to the real Milestone 2 and final dates.

### Phase 0: Foundation (week 1)

1. CI (GitHub Actions with PostgreSQL + ClamAV services), branch protection. *(Abraham)* **Done (2026-11-15):** `.github/workflows/ci.yml` runs lint, tests (PostgreSQL and ClamAV services) and a Trivy security check (dependencies, secrets, Dockerfile, Docker image) on every PR and push to `main`; results go to `scanresults.md` after each merge; findings with no fix are recorded in `acceptedrisk.md`. Branch protection not yet turned on.
2. SQLAlchemy, Alembic, Docker Compose (app, worker, postgres, clamd), `settings.py`; move `ApplicationStore` to PostgreSQL with M1 tests unchanged. *(Ketan)* **Done:** PostgreSQL and ClamAV run in Docker Compose (`compose.yaml`); the database is not installed on the host.
3. **Orchestrator skeleton**: run/step/job tables, inline runner for tests, worker process, retry/backoff, two dummy agents, and tests for retry, reject, needs-review, idempotency and cancel-on-erasure. *(Ketan)*
4. Agent base contract (`AgentResult`, Pydantic I/O) and fake adapters (storage, clamd, LLM). *(Ketan)*
5. Auth, roles, seed data. *(Aditya)* **Done:** email and password sign-in with session cookies; roles recruiter, applicant, hiring manager; HR-created accounts only (seed and `python -m jobsboard.users`); Example Group offices New York (US HQ), London and Dublin; stage moves, the pipeline view and the workflow page are recruiter-only.
6. Design docs plus gap checks for S-6, S-7 and S-4 (S-2 and S-5 by Phase 2), and gap checks for the existing S-8, S-9 and agent 1–6, 8 and 9 docs. *(owners)* **S-6, S-7 and S-4 done (2026-11-15):** design docs gap-checked and adjudicated; AC-9, AC-11, AC-12 and AC-13 tests written and skipped. S-8, AG-1, AG-2 and AG-3 gap-checked and adjudicated 2026-11-15 (AC-14 and AC-21 to AC-23 tests written, skipped). S-17 written and S-17 and AG-4 gap-checked 2026-11-15 (AC-24 to AC-30 tests written, skipped; Q-10, Q-11, Q-15 answered as A-15 to A-17). S-17 built 2026-11-15 (AC-26, AC-28 to AC-30 pass; migration 0009). Warden (AG-4) built 2026-11-15 (AC-24, AC-25 pass; migration 0010). AG-5 (Scout) and AG-6 (Gauge) revised and gap-checked 2026-11-16 (contract tests written, skipped). Scout built 2026-11-16 (AC-27 passes; migration 0011). Gauge built 2026-11-16 (resumes are scored automatically; no migration). S-3 built 2026-11-16 (AC-6 to AC-8 pass; Q-6 answered as A-18). S-18 AC-31 and AC-32 pass 2026-11-16 (test setup only; no code change). S-9 and AG-9 (erasure) revised and gap-checked 2026-11-16 (AC-15, AC-34 and Sweeper contract tests written, skipped; AC-33 setup written). Erasure built 2026-11-16 (AC-15, AC-33, AC-34 pass; migration 0012; retention and deadline checks in the worker); no acceptance test is skipped. S-11 (compare candidates) designed and gap-checked 2026-11-16 (D1 to D4 decided by Aditya), built 2026-11-16 (AC-17 passes; migration 0013). S-5 and AG-8 Herald (notifications) designed and gap-checked 2026-11-16 (D1 to D3 decided by Aditya), built 2026-11-16 (AC-10 passes; migration 0014). S-12 and AG-7 Narrator (explanations) designed and gap-checked 2026-11-16 (D1 to D4 decided by Aditya; AC-18 and Narrator contract tests written, skipped), built 2026-11-16 (AC-18 passes; migration 0015). Q-1 and Q-2 answered 2026-11-16 (A-19, A-20); S-2, S-13 and Herald's stage_changed designed and gap-checked 2026-11-16 (AC-5, AC-19 and three stage_changed tests written, skipped), built 2026-11-16 (AC-5, AC-19 pass; migration 0016). OCR dependency approved and S-14 designed and gap-checked 2026-11-16 (accuracy measured on synthetic scans; D1 to D3 decided by Aditya; AC-20 written, skipped), built 2026-11-16 (AC-20 and the accuracy test pass in CI and Docker; migration 0017). Q-4 answered (A-21) and S-10 designed and gap-checked 2026-11-16 (AC-16 written, skipped), built 2026-11-16 (AC-16 passes; migration 0018). Every story in the backlog (S-1 to S-18) is built. Since then (2026-11-16 to 2026-11-18): the S-18 review endpoints and one-command demo (PR #47), the portal designed and built (PRs #48, #49; `docs/design/portal.md`), the sign-in limit (PR #50; A-22, `docs/design/login-limit.md`), logging for the app and worker (PRs #51, #52), and fixes from a browser review of the portal (PR #53). Still to do: S-2, S-5, and gap checks for S-9 and AG-4 to AG-9.

**Exit:** CI green; `docker compose up` gives login plus a worker running a dummy workflow end to end.

### Phase 1: Core flow (weeks 1–2), target Milestone 2

7. S-6 postings, S-7 apply with consent; AC-11 to AC-13. *(Aditya)* **S-6 built 2026-11-15:** AC-11 and AC-12 (real restart test) pass. **S-8 AC-14 and S-15 AC-21 to AC-23 built 2026-11-15** (upload, Porter, Sentinel in full, Scribe); storage alert emails built (A-14, Mailpit locally). S-8 complete. **S-4 scoring built 2026-11-15:** AC-9 passes (Gauge, AG-6, still to come). **S-7 built 2026-11-15:** AC-13 passes; consent (S-16) and jurisdiction (S-17) are added to the same apply request later.
8. Agents 1 Intake, 2 Security scan, 3 Extraction; AC-14; EICAR test file refused. *(Abraham)*
9. Agent 4 Compliance: jurisdiction resolver, UK/EU/OTHER profiles, rule-based redaction and flags. *(Aditya)*
10. Agent 5 Skill extraction (rules first, then LLM) and agent 6 Scoring; AC-9; S-3 ranking and AC-6 to AC-8 un-skipped; posting-change workflow. *(Ketan)*
11. Pipeline page and the missing S-1 tests. *(Aditya)*
12. Evaluation set built; extraction and ranking accuracy run for both extractors. *(Ketan; Aditya arranges recruiter labeling)*
13. **Cut-line decision at Milestone 2** (proposal §3): if the LLM extractor doesn't match or beat the rules, ship rules only and drop S-12. Record it in `docs/proposal_followup.md` and the ledger. *(Aditya decides)*

**Exit:** post → apply → upload → scan → extract → redact → skills → score → ranked list works, with a workflow page showing each step. Upload reliability script passes.

### Phase 2: Applicant side, erasure, deploy (week 3)

14. Agent 8 Notification; S-2 (AC-5, after Q-1), S-5 (AC-10). *(Aditya)*
15. Agent 9 Erasure, the retention job, and the audit log; AC-15 plus the "nothing left" test, including workflow tables and the LLM cache. *(Abraham)*
16. Deploy with Docker Compose: app, worker, clamd and PostgreSQL in Docker, with files in a local-disk volume (2 GiB cap). *(Abraham)*

**Exit:** all above-the-line ACs pass in CI and on the deployed app.

### Phase 3: Measures, stretch, report (week 4)

17. Run both success measures and the scan check on the deployed stack. *(Abraham)*
18. Recorded end-to-end walkthrough, including a refused malware file, a flagged document, and an erasure. *(Abraham)*
19. Stretch, in order and only if everything is green: S-10, S-14 OCR in agent 3, agent 7 Explanation (S-12), LLM PII classifier in agent 4, S-13, S-11.
20. Traceability, ledger, README, report PDF. *(Aditya)*

**Buffer:** keep the last 3–4 days free.

### 5.3 Cut line for the new stages

| Above the line | Below the line |
| --- | --- |
| Orchestrator, agents 1, 2, 3, 4 (rules only), 5, 6, 8, 9 | Agent 7 (explanation), OCR in agent 3, LLM classifier in agent 4, Presidio |

The security scan and compliance agent are **new scope beyond the proposal**. They are recorded in `docs/proposal_followup.md` (the "final submission" table) and in the backlog as S-15 to S-18 with AC-21 to AC-33 (cut line in `backlog/backlog.md` §4e). If time runs short, the first cut is agent 4's special-category flags (keep consent and redaction), then the ClamAV call (keep the structural checks).

## 6. Open questions that block work

These are "stop and ask" until a recruiter or the team answers them. If no one answers by the date, the team decides and logs the decision as an A entry, not as evidence.

| Q | Blocks | Need by | Suggested route |
| --- | --- | --- | --- |
| Q-1 Applicant stage labels | S-2 (AC-5) | Phase 2 | Ask INT-01/INT-02 recruiters; fallback: internal names, logged |
| Q-6 Tie order | S-3 endpoint, accuracy script | Phase 1 step 10 | Team decision; needed for a deterministic top 5 |
| OQ-4 (S-3) Rejected/unscored in ranked list | S-3 endpoint | Phase 1 step 10 | Ask a recruiter |
| OQ-4 (S-1) Apply twice | S-7 | Phase 1 step 7 | Ask a recruiter; fallback: block duplicates, logged |
| Q-9 Synonyms | Skill extraction quality | Phase 1 step 10 | Ask INT-03; directly affects the accuracy measure |
| Q-10 `RETENTION_DAYS_UK`, `_EU`, `_OTHER` | Retention job | Phase 2 | Ask a recruiter or Legal/DPO contact; no value invented |
| ~~Is the company established in the UK or EU?~~ **Answered 2026-11-15:** US headquarters with UK and EU offices; rules stay per jurisdiction (§4.2) | — | — | Logged as A-8 |
| Q-11 Transfer basis each UK/EU office uses (DPF, SCCs, IDTA) | Privacy notice text, `offices.transfer_basis` | Phase 2 | Team decision for the fictional company, logged; the report says Legal would decide |
| Q-12 May out-of-jurisdiction recruiters see original files before Interview? | Access rules in §4.2, cross-border tests in §7 | Phase 1 step 9 | Team decision, logged; proposed default is no |
| Q-13 Which LLM provider counts as `uk_eu_approved` | Whether UK/EU candidates get LLM or rules extraction | Phase 1 step 10 | Team decision; default is none, so UK/EU use rules |
| Q-14 Who is told about a file refused by the scan (applicant only, or the recruiter too?) | Agent 2, notifications | Phase 1 step 8 | Team decision, logged |
| Q-15 Which document findings need review vs automatic redaction | Agent 4 | Phase 1 step 9 | Ask a recruiter or DPO contact |
| `ERASURE_MAX_MINUTES` value (backlog setting, not yet agreed) | Agent 9 | Phase 2 | Proposed 5 (proposal); log as an A entry before building, unless Legal says otherwise |
| ~~`MAX_UPLOAD_MB` value~~ **Decided 2026-11-15:** 10 MiB per file (A-12), enforced by the storage layer | — | — | Logged as A-12 |
| Q-3, Q-4, Q-5, Q-7 | nothing above the line | — | Leave open |

A 15-minute follow-up with two of the original recruiters could close most of these.

## 7. Evaluation plan

- **Upload reliability (proposal §4):** `eval/upload_reliability.py` sends 100 files (about 50 PDF and 50 DOCX, up to `MAX_UPLOAD_MB`; JPEG only if S-14 ships, see §2) through the full workflow, restarts the app and the worker, downloads each file, and compares SHA-256. Pass = 100/100.
- **Scoring accuracy (proposal §4):** 10 postings × 10 resumes (team-written, synthetic or licensed, never real private data in the public repo). A recruiter labels the top 5 blind. `eval/scoring_accuracy.py` runs the workflow and reports overlap per posting. Pass = at least 4 of 5 on at least 8 of 10 postings. Run it with both extractors. Tune weights only on a separate 2–3 posting set.
- **Extraction accuracy (supporting):** precision and recall of skills on 20 hand-labeled resumes, per extractor.
- **Security scan check:** `eval/scan_check.py` sends the EICAR test file, a macro DOCX, a PDF with JavaScript, and 20 clean files. Pass = all bad files refused, all clean files accepted.
- **Compliance check:** fixture resumes containing an email, phone, date of birth and a health mention, each run for a UK, a German (EU), a Norwegian (EEA), a US and an unknown-country applicant. Pass = identifiers missing from `redacted_text` for all; health redacted and flagged for UK/EU/EEA/unknown and flagged only for US; the LLM mock received no identifier and was not called for UK/EU when no approved provider is set; retention dates match each profile.
- **Jurisdiction tests:** table tests for the country mapping (all 30 EEA codes, GB, others); stricter-of rule (US employee applying to a London posting gets UK); unknown country gets EU; moving an employee to another office after applying does not lower an existing application's jurisdiction; a US employee applying to a US posting gets `OTHER`; a UK employee applying to a US posting gets `UK`; the privacy notice names the posting office's legal entity and transfer basis.
- **Cross-border access tests (wait for Q-12):** if Q-12 confirms the default, a US recruiter sees a UK candidate's redacted text but gets 403 on the original file until the candidate reaches Interview; a UK recruiter sees it at once.
- **Erasure by jurisdiction:** AC-15 and the "nothing left" test run once for each of UK, EU and OTHER.
- **Tests:** AC tests named with their AC id; contract tests per agent; workflow tests for retry, reject, review, idempotency and cancel-after-erasure; the LLM always mocked in CI.

## 8. Team split and working method

| Member | Owns | Agents | Portal and other |
| --- | --- | --- | --- |
| Aditya Pothuri (PM) | Portal + compliance | 4 Compliance, 8 Notification | Auth, S-6, S-7, S-1 UI, S-2, S-5; open questions, recruiter labeling, report |
| Ketan Verma (Tech Lead) | Orchestrator + scoring | 5 Skill extraction, 6 Scoring, 7 Explanation | Orchestrator, DB layer, S-3, S-4; code review before merge |
| Abraham Eapen (QA/DevOps) | Ingestion + erasure | 1 Intake, 2 Security scan, 3 Extraction, 9 Erasure | CI, Docker, deploy, success measures, walkthrough |

The orchestrator contract (§3.4) and the agent base (`AgentResult`) are frozen at the end of Phase 0, so all three people can build agents in parallel against fakes.

Per story or agent: design doc → gap check → tests → agent build plan approved by a person → one bounded task per AC → PR reviewed by another member with CI green → ledger entry and traceability row.

## 9. Risks and mitigations

| Risk | Effect | Mitigation |
| --- | --- | --- |
| The workflow redesign adds work | Core stories slip | Orchestrator stays minimal (PostgreSQL queue, no framework), built and frozen in Phase 0; new stages have their own cut line (§5.3). |
| Orchestrator bugs (stuck or duplicate jobs) | Applications never scored | Idempotent steps, lock timeouts, workflow tests, and the workflow page to see stuck runs; a "retry run" button for recruiters. |
| Async work makes tests flaky | Unreliable CI | Inline runner in tests; only one worker integration test. |
| Scoring accuracy measure fails | Proposal measure missed | Both extractors; synonyms ready for Q-9; separate tuning set; report honestly. |
| LLM invents skills, costs money, or goes down | Wrong scores, flaky demo | Schema check, grounding check, cache, fallback to rules, mocked in CI. |
| ClamAV is heavy (signature download, memory) | Slow CI or deploy | Sidecar container with cached signatures; structural checks still run if clamd is down; the step returns `retry`, and after the third attempt the run fails and shows on the workflow page (AG-2 R4, AC-31), where a recruiter can retry it. |
| Redaction misses identifiers | Personal data reaches the LLM | Fixture tests; LLM agents read only `redacted_text`; LLM explanation stays below the line. |
| Wrong jurisdiction (missing or wrong work country) | UK/EU candidate gets the baseline profile | Work country comes from HR data, not guessing; unknown means EU; stricter-of rule; jurisdiction shown on the recruiter's workflow page. |
| UK/EU candidates scored by rules while others get the LLM | Unequal treatment between groups | Report accuracy per extractor; if the LLM wins, configure an approved provider rather than keep two standards; recruiter makes every decision. |
| Transfers of UK/EU data to US HQ lack a valid basis | Real deployment would break UK/EU law | Single EU data region, redacted text for cross-border viewers, transfer basis recorded per office; named as a limit in the report. |
| EU works council objects to an HR scoring tool | Rollout blocked in some EU offices | Out of scope for the course; named in the report as a rollout step. |
| Legal detail in this plan is out of date or simplified | Wrong claims in the report | Rules sit in config profiles; check current ICO and EDPB guidance before the report; state that no legal review was done. |
| Erasure misses data (workflow steps, cache, logs) | GDPR claim false | Cascades cover workflow tables; cache keyed by hash and deleted; "nothing left" test checks every table and storage prefix; cancel running workflows on erasure. |
| Recruiter not available to label | No accuracy result | Ask in week 1; small, short resumes; INT-03/04 hiring manager as backup. |
| Public repo with interview notes | Consent problem (ledger entry 24: INT-03 agreed to "report only") | Re-confirm with INT-03 or make the repo private until grading. |

## 10. Definition of done

- All above-the-line ACs pass in CI; no test skipped without a reason naming its AC.
- Every above-the-line agent has a design doc and contract tests, and the workflow tests pass.
- Deployed app and worker reachable; walkthrough recorded, including a refused file, a flagged document and an erasure.
- Upload reliability 100/100; scoring accuracy reported for both extractors; scan and compliance checks pass.
- New scope (security scan, compliance agent) recorded in `docs/proposal_followup.md` and the backlog.
- Ledger, traceability CSV, README and report PDF in sync with the final commit.
