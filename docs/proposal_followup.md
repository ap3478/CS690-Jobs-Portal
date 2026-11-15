# 1. Proposal follow-up

**Items from the approval feedback:** No items.

**Scope changes since the proposal.** The approval asked for none; we record them here so a reviewer can check the backlog against the proposal.

| Proposal commitment | Change | Why | Where |
| --- | --- | --- | --- |
| "Apply with documents" covers PDF, DOCX, and JPEG/PNG scans with OCR | Split in two. PDF and DOCX upload stays above the cut line (S-8). Scanned images with text extraction became S-14, below the cut line. | Only one interviewee mentioned unusual formats, and that company sends them back to HR rather than reading them (E-19, INT-04:P08). | `backlog/backlog.md` S-8, S-14, §4e |
| LLM-written fit explanation, dropped only if extraction accuracy fails by Milestone 2 | Moved below the cut line now (S-12). The rule-based fit score (S-4) and ranking (S-3) stay above it. | No interview supports it; it rests only on A-7. | `backlog/backlog.md` S-12, §4e |
| Erasure completes "within 5 minutes" | Kept as the named setting `ERASURE_MAX_MINUTES` (AC-15). | No interviewee or Legal contact confirmed the number. | `backlog/backlog.md` §4 settings table |
| Fit score as the core feature | The status pipeline (S-1) is built first. | Applicant silence and unreliable stage data were the strongest evidence (E-1, E-2, E-5, E-6). | `docs/interviews/lesson.md` |

**Scope changes for the final submission (agent workflow redesign, 2026-11-15).** These come from the team's own review of document ingestion and GDPR handling, not from the approval feedback or the interviews. The full plan is `docs/plans/implementation_plan_v2.md`.

| Proposal commitment | Change | Why | Where |
| --- | --- | --- | --- |
| A web app that handles each application in one request | The app becomes a **stage-agent workflow**: intake, security scan, extraction, compliance, skill extraction, scoring, explanation (stretch), notification and erasure are separate agents with typed contracts, run in order by a small orchestrator that records every step. | Each stage can be built, tested and swapped on its own, and a failed or held step is visible instead of silently losing an application. Only the free-text stages may use an LLM; scoring, ranking, the S-1 rules and erasure stay deterministic (proposal §5 Check 2). | `docs/design/architecture.md`, `docs/design/AG-1.md` to `AG-9.md`, `backlog/backlog.md` S-18 |
| "Apply with documents" stores what the applicant uploads | **New scope:** every uploaded file is scanned for malware and active content (ClamAV plus structural checks for DOCX macros, PDF JavaScript and zip bombs) before any person or later stage can read it. | Recruiters open applicants' files on company machines; an unscanned upload path is a security hole the proposal did not cover (A-10). | `backlog/backlog.md` S-15, AC-21 to AC-23; `docs/design/AG-2.md`, `docs/design/S-8.md` |
| Right to erasure is the only privacy feature | **New scope:** a compliance agent applies UK GDPR (with DPA 2018) or EU GDPR rules to UK and EU/EEA candidates and a lighter baseline to everyone else: privacy-notice acknowledgement, redaction of identifiers before any LLM call, flags for special-category data, retention dates, and an LLM-allowed flag. | The company is a global employer with a US headquarters and UK and EU offices (A-8), so personal data of UK and EU candidates must be handled under those laws. The rules live in per-jurisdiction profiles, not code branches. No legal review was done (A-9); each rule cites an official source in `docs/design/compliance-sources.md`. | `backlog/backlog.md` S-16, AC-24 to AC-27; `docs/design/AG-4.md` |
| No office or country in the data model | **New scope:** an `offices` table (US HQ, UK and EU offices, each a legal entity). Employees and postings belong to an office, and the stricter of the two offices' jurisdictions applies, frozen at apply time. | Needed to pick the compliance profile without guessing from IP address or resume text (A-8). | `backlog/backlog.md` S-17, AC-28 to AC-30; `docs/design/architecture.md` §5 |
| Erasure removes "the application and its files" | Erasure now also covers workflow step outputs, the quarantine area, the LLM cache, and cancels any running workflow for that applicant (AC-33, AC-34). | The workflow adds new places where personal data can sit. | `docs/design/S-9.md`, `docs/design/AG-9.md` |

New cut line for these items (`backlog/backlog.md` §4e): the orchestrator, security scan and rule-based compliance are above the line; the LLM PII classifier, OCR and the LLM explanation stay below it. If time runs short, the first cut is the special-category flags in S-16 (keep the notice and redaction), then the ClamAV call in S-15 (keep the structural checks).
