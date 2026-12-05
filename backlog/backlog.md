# 4. Backlog

Evidence IDs refer to `evidence/evidence_log.md`. Stages are written as in A-1: Applied, Screened, Interview, Offer, Rejected.
Named settings stand for values the interviews did not settle. No criterion picks a number for them.

| Setting | Meaning | Open because |
| --- | --- | --- |
| `APPLICANT_STAGE_LABELS` | Map from each internal stage to the label an applicant sees | Set by the team, A-19 (answers Q-1); Withdrawn added by A-21 |
| `ERASURE_MAX_MINUTES` | Longest time between an erasure request and full removal | Our proposal says 5; no interviewee or Legal contact has confirmed it |
| `EXPLANATION_MAX_WORDS` | Maximum length of a fit explanation | A-7; no evidence |
| `MAX_UPLOAD_MB` | Largest file an applicant may upload | Set to 10 (MiB) by the team, A-12 (2026-11-15); no interviewee gave a limit |
| `RETENTION_DAYS_UK`, `RETENTION_DAYS_EU`, `RETENTION_DAYS_OTHER` | Days an application is kept after its posting closes, per jurisdiction | Set to 180 each by the team, A-15 (answers Q-10) |
| `DATA_REGION` | Region where the database and file storage run | Plan default is one EU region; Q-11 |
| `LLM_PROVIDERS` (with a `uk_eu_approved` flag each) | Which LLM providers may receive redacted text for UK and EU candidates | Q-13 |
| `W_REQ`, `W_PREF` | Weights of required and preferred skills in the fit score | A-11 |
| `HEALTH_WINDOW_MINUTES`, `HEALTH_DOWN_AFTER_FAILURES`, `HEALTH_DEGRADED_FAILURE_RATE`, `HEALTH_MAX_QUEUE_WAIT_SECONDS`, `HEALTH_PING_TIMEOUT_SECONDS` | When S-19 calls an agent down, degraded or idle | Set to 60, 5, 0.2, 300 and 2 by the product owner, A-23 (2026-12-01); no evidence |

## 4a, 4b. Stories and evidence trace

| ID | Story (Connextra) | Evidence trace |
| --- | --- | --- |
| S-1 | As an **HR recruiter**, I want to move each applicant forward one stage at a time (Applied → Screened → Interview → Offer), or to Rejected, with any other move refused, so that the pipeline shows each applicant's true stage and I don't rebuild stage data by hand for reports and audits. | E-5, E-6, E-7. The move rules rest on A-1, A-2, A-3. |
| S-2 | As an **internal applicant**, I want to see my application's current stage on the board so that I am not left on "Submitted" for weeks or chasing the recruiter for news. | E-1, E-2, E-3 |
| S-3 | As an **HR recruiter**, I want all applicants for a posting listed by fit score, with anyone missing a required skill flagged "Does not meet minimum" and never ranked above an applicant who meets them all, so that I review qualified candidates first instead of reading every resume. | E-11, E-12, E-13, E-14. The meaning of "meets minimum" rests on A-5. |
| S-4 | As an **HR recruiter**, I want each application to show a 0–100 fit score with the required and preferred skills matched and missing, so that I can see quickly how a resume maps to the job description. | E-11, E-13 |
| S-5 | As an **internal applicant**, I want the system not to notify my current manager when I apply, so that I can explore a move without risk to my current role. | E-8, E-9, E-10 |
| S-6 | As an **HR recruiter**, I want to post a job with title, description, level, location, and required and preferred skills on the internal board, so that employees can see in one place whether a role is open to them. | E-10, E-16 |
| S-7 | As an **internal applicant**, I want to apply from the posting with my employee account, without creating a separate candidate account or retyping my work history, so that applying internally is no harder than applying externally. | E-16, E-17 |
| S-8 | As an **internal applicant**, I want to upload my resume as PDF or DOCX, so that I don't have to convert it before applying. | E-18, E-19 |
| S-9 | As an **applicant**, I want to request deletion of my application data and see that it was removed, so that I know my resume does not stay on file. | E-20 |
| S-10 | As an **HR recruiter**, I want withdrawn applicants recorded separately from rejected ones, so that compliance exports don't need cleaning by hand. | E-6 |
| S-11 | As a **hiring manager**, I want to compare shortlisted candidates side by side with their fit scores and matched and missing skills, so that I don't keep a personal spreadsheet. | E-15 |
| S-12 | As an **HR recruiter**, I want a short written explanation of each applicant's fit, so that I can pass the reasoning to the hiring manager. | **Assumption**, rests on A-7. Clarifying question: *"The last time you wrote up why a candidate fit a role, what did you include, who read it, and how long did it take?"* |
| S-13 | As an **internal applicant**, I want a rejection notice that tells me the stage I reached and whom to ask for feedback, so that I can learn why without relying on knowing the hiring manager. | E-3, E-4 |
| S-14 | As an **HR recruiter**, I want text extracted from resumes uploaded as scanned images (JPEG or PNG), so that I don't have to send applicants or HR back for a file in a proper format. | E-19. Rests also on A-6 (English documents). |
| S-15 | As an **HR recruiter**, I want every uploaded file checked for malware and active content before I or the system open it, so that reading an applicant's resume cannot infect my machine or the system. | **Assumption**, rests on A-10 (team review of the upload path; new scope, see `docs/proposal_followup.md`). |
| S-16 | As an **internal applicant in the UK or the EU**, I want my identifying and sensitive details removed before any automated processing, and my data kept and handled under my jurisdiction's rules, so that applying internally does not expose my personal data. | E-20 (applicants worry their data stays on file). Rests also on A-8 and A-9; new scope, see `docs/proposal_followup.md`. |
| S-17 | As an **HR recruiter**, I want every employee and every posting to belong to an office (US headquarters, UK or EU), so that the right privacy notice and data rules apply to each application without anyone choosing them by hand. | **Assumption**, rests on A-8. |
| S-18 | As an **HR recruiter**, I want to see each processing step of an application (scan, extraction, compliance, scoring) with its status, and to approve or refuse anything held for review, so that no application is silently stuck or dropped. | **Assumption**, a design need of the agent workflow (`docs/design/architecture.md`). Supports E-12 indirectly: a stuck or failed step would otherwise leave an applicant out of the ranked list. |
| S-19 | As an **IT or support admin**, I want one page that shows every workflow run with each agent step's status, attempts and timing, and whether each agent and the services it needs are healthy, so that I can see a stuck, failing or down agent before recruiters notice missing applications. | **Assumption**, a design need of running the agent workflow, requested by the product owner (ap3478) on 2026-12-01. Supports E-12 indirectly, as S-18 does. Thresholds rest on A-23. |

## 4c. INVEST check

P = pass. Each fail names the specific problem.

| Story | I | N | V | E | S | T |
| --- | --- | --- | --- | --- | --- | --- |
| S-1 | P | P | P | P | P | P |
| S-2 | **Fail:** depends on S-1 being built first; there is no stage to show until a recruiter can change it. | P | P | P | P | P |
| S-3 | **Fail:** depends on S-4 producing fit scores and matched skills. | P | P | **Fail:** cannot size the override work until Q-5 (recruiter override of the flag) is answered. | P | P |
| S-4 | P | P | P | **Fail:** skill extraction method (LLM vs keyword and synonym matching, Q-9) is not chosen. | **Fail:** covers skill extraction, scoring, and display, more than one iteration. Split extraction from scoring. | P |
| S-5 | **Fail:** depends on S-1, because the notify point (Q-7) is a pipeline stage. | P | P | P | P | P |
| S-6 | P | P | P | P | P | P |
| S-7 | P | P | P | **Fail:** effort depends on whether employee sign-in must use SSO (A-4, Q-8). | P | P |
| S-8 | **Fail:** depends on S-7, since a resume is uploaded as part of an application. | P | P | P | P | P |
| S-9 | **Fail:** depends on S-7 and S-8 deciding where application data and files are stored. | P | P | **Fail:** removal across the database and file storage, plus an anonymized audit record, cannot be sized before storage is chosen. | P | P |
| S-10 | **Fail:** depends on S-1's stage model. | **Fail:** blocked by Q-4 (who can set Withdrawn). | P | P | P | P |
| S-11 | **Fail:** depends on S-4 for scores and skills. | P | P | P | P | P |
| S-12 | **Fail:** depends on S-4. | P | **Fail:** value rests only on A-7; no interview supports it. | P | P | **Fail:** "a good explanation" has no objective check beyond length and named skills. |
| S-13 | **Fail:** depends on S-1 (needs the Rejected move). | P | P | P | P | P |
| S-14 | **Fail:** depends on S-8's upload path. | P | P | **Fail:** OCR accuracy on phone photos is unknown until we test it on sample scans. | P | P |
| S-15 | **Fail:** depends on S-8's upload path and S-18's workflow. | P | **Fail:** no interview supports it; rests on A-10. | P | P | P |
| S-16 | **Fail:** depends on S-17 for the jurisdiction and on S-8 for the text. | **Fail:** retention values and review rules wait on Q-10 and Q-15. | P | **Fail:** the size of the special-category rules is unknown until fixture resumes are written. | **Fail:** covers notice, redaction, flags, retention and the LLM flag; split the special-category flags out if time runs short (§4e). | P |
| S-17 | P | P | **Fail:** rests on A-8, not on interview evidence. | P | P | P |
| S-18 | P | P | **Fail:** no interview supports a step view; its value is that no application is lost. | P | P | P |
| S-19 | **Fail:** depends on S-18's Conductor tables. | P | **Fail:** no interview supports it; its value is operational. | P | P | P |

## 4d. Acceptance criteria

| AC | Story | Given | When | Then |
| --- | --- | --- | --- | --- |
| AC-1 | S-1 | an application for posting P is at Applied | the recruiter moves it to Screened | the pipeline view for P lists the application under Screened and no longer under Applied |
| AC-2 | S-1 | an application for posting P is at Applied | the recruiter tries to move it straight to Interview | the request is refused with an "invalid transition" error naming Applied and Interview, and the pipeline view for P still lists it under Applied |
| AC-3 | S-1 | an application for posting P is at Interview | the recruiter moves it to Rejected | the pipeline view for P lists the application under Rejected |
| AC-4 | S-1 | an application for posting P is at Rejected | the recruiter tries to move it to Screened | the request is refused with an "invalid transition" error naming Rejected and Screened, and the pipeline view for P still lists it under Rejected |
| AC-5 | S-2 | the recruiter has moved the applicant's application to Interview | the applicant opens their applications list | the application shows the label `APPLICANT_STAGE_LABELS["Interview"]`, not "Submitted" |
| AC-6 | S-3 | posting P requires {Java, kdb+}; applicant A has both with fit score 40; applicant B has only Java with fit score 90 | the recruiter opens the ranked list for P | A is listed above B, and B shows the flag "Does not meet minimum" while A shows no flag |
| AC-7 | S-3 | posting P requires {Java}; applicants A, B, C all have Java, with fit scores 55, 80, 70 | the recruiter opens the ranked list for P | the list shows B, C, A in that order, with no flags |
| AC-8 | S-3 | posting P requires {Java, kdb+}; applicant B (stage Applied) has only Java | the recruiter opens the ranked list for P | B still appears in the list, flagged "Does not meet minimum", and B's stage is still Applied |
| AC-9 | S-4 | posting P requires {Java, PostgreSQL} and prefers {Kubernetes}; a resume lists Java and Kubernetes | the recruiter opens that application | it shows matched required: Java; missing required: PostgreSQL; matched preferred: Kubernetes; and a fit score from 0 to 100 |
| AC-10 | S-5 | an employee whose current manager is M has an account on the board | the employee submits an application | M's notifications list shows no entry about the application |
| AC-11 | S-6 | a recruiter is signed in | they post a job with title, description, level, location, and required and preferred skills | the internal board lists the posting with its level and location |
| AC-12 | S-6 | a posting is listed on the board | the server restarts | the board still lists the posting with the same fields |
| AC-13 | S-7 | an employee is signed in to the board | they apply to a posting | the application appears in their applications list, and they were not asked to create a separate candidate account |
| AC-14 | S-8 | an applicant has a DOCX resume | they upload it with their application | the recruiter's view of the application lists the file by name, and its download has the same SHA-256 hash as the original |
| AC-15 | S-9 | an applicant has an application with an uploaded resume | they request erasure | within `ERASURE_MAX_MINUTES` the recruiter's pipeline no longer lists them and the resume download returns "not found" |
| AC-16 | S-10 | an application is at Interview | it is recorded as withdrawn | the pipeline export lists it as Withdrawn and not as Rejected |
| AC-17 | S-11 | three applications for P are at Interview | the hiring manager opens the comparison view for P | one view shows all three, each with fit score and matched and missing required skills |
| AC-18 | S-12 | an application has a fit score with at least one matched and one missing required skill | the recruiter opens it | a written explanation of at most `EXPLANATION_MAX_WORDS` words names at least one matched and one missing required skill |
| AC-19 | S-13 | an application is at Interview | the recruiter moves it to Rejected | the applicant's view shows the label `APPLICANT_STAGE_LABELS["Interview"]` as the last stage reached and a named contact for feedback |
| AC-20 | S-14 | an applicant uploads a PNG scan of a resume whose text includes "PostgreSQL" | the recruiter opens the application | the application's extracted text includes "PostgreSQL" |
| AC-21 | S-15 | an applicant uploads the EICAR test file renamed `resume.pdf` | the upload has been processed | the application shows "file refused: failed security scan", the recruiter cannot download the file, and no text was extracted from it |
| AC-22 | S-15 | an applicant uploads a DOCX that contains a macro (`word/vbaProject.bin`) | the upload has been processed | the file is refused with the reason "active content", and the recruiter cannot download it |
| AC-23 | S-15 | an applicant uploads a clean DOCX resume | the upload has been processed | the scan step is recorded as clean with the scanner's version, and the recruiter can download the file with the same SHA-256 hash as the original |
| AC-24 | S-16 | a UK-office employee applies to a UK posting with a resume containing their email, phone number, date of birth, and a health condition | the compliance step runs | the text used for skill extraction contains none of the four, the findings list `date_of_birth` and `health` by kind only (no values), and the application is held for review |
| AC-25 | S-16 | a US-office employee applies to a US posting with the same resume | the compliance step runs | the text used for skill extraction contains no email, phone number or date of birth, a `health` finding is recorded, and the application is not held for review |
| AC-26 | S-16 | an employee has not acknowledged the privacy notice | they try to submit an application | the application is not submitted and the applicant is shown the notice to acknowledge |
| AC-27 | S-16 | a UK applicant's application and no LLM provider marked `uk_eu_approved` | skill extraction runs | the LLM client is not called and the application's skills are recorded with source "rules" |
| AC-28 | S-17 | a US-office employee applies to a posting owned by the London office | the application is created | the application's jurisdiction is UK, and the privacy notice shown names the London office's legal entity |
| AC-29 | S-17 | a UK-office employee has an application with jurisdiction UK | HR moves the employee to the US office | the existing application's jurisdiction is still UK |
| AC-30 | S-17 | an employee whose office has no country set | they apply to a US posting | the application's jurisdiction is EU |
| AC-31 | S-18 | the virus scanner is unavailable | an application's document workflow reaches the security scan step | after 3 attempts the recruiter's workflow page shows the run as failed at "security scan" with 3 attempts and the error |
| AC-32 | S-18 | an application is held for review at the compliance step | the recruiter approves it | the run continues through scoring, and the application appears in the posting's ranked list |
| AC-33 | S-18 | an application's document workflow has not finished | the applicant requests erasure | the run is cancelled and no later step writes any data for that application |
| AC-34 | S-9 | an applicant's application has finished its document workflow | they request erasure and it completes | no database table holds a row for that application (including workflow steps and skills), no stored object remains under `quarantine/` or `clean/`, and the audit log holds one erasure record with no personal data |
| AC-35 | S-19 | a document run that retried the security scan once and is held for review at extraction | a support admin opens the workflow monitor | the run shows intake and security scan as passed (security scan with 2 attempts and their total time), extraction as needs review, and every later step as not reached, in workflow order |
| AC-36 | S-19 | the virus scanner does not answer | a support admin opens agent health | the scanner shows as down, the security scan agent shows as down with the reason "Needs scanner, which is down", and the overall status is down |
| AC-37 | S-19 | a recruiter, hiring manager or applicant is signed in | they ask for the workflow monitor or agent health | they get 403 `forbidden`; and no response to a support admin ever contains a step's output or input hash |

Q entries are not quietly settled. AC-21 to AC-37 pick no retention value (Q-10), transfer basis (Q-11), cross-border file access rule (Q-12), approved LLM provider (Q-13; AC-27 uses the default of none), refused-file audience (Q-14), or review list beyond the two kinds in AC-24 (Q-15). AC-2 and AC-4 apply A-2 and A-3, which are explicit, logged assumptions. AC-16 records Withdrawn separately from Rejected, which E-6 supports; it leaves open who sets it and whether it can be reopened (Q-4). No criterion moves an application out of Offer (Q-3), orders tied scores (Q-6), overrides a flag (Q-5), matches synonyms (Q-9), or picks a stage at which a manager is told (Q-7). AC-10 covers only submission, which INT-04:P12 supports.

## 4e. Ranking and cut line

Revised 2026-11-15 for the agent workflow redesign (`docs/plans/implementation_plan_v2.md` §5.3). S-15 to S-18 are new scope recorded in `docs/proposal_followup.md`.

| Rank | Story | Why it is above the line |
| --- | --- | --- |
| 1 | S-6 | Every other story needs a posting, and missing level and location stopped a real applicant from applying (E-10). |
| 2 | S-7 | Applications must exist before any pipeline or ranking work, and the separate-account step was a real barrier (E-17). |
| 3 | S-1 | Accurate stages fix the hand cleaning in E-5 and E-6, and S-2, S-5, S-10, and S-13 build on them. |
| 4 | S-2 | Applicant silence was the strongest pain we heard (E-1, E-2). |
| 5 | S-5 | Fear of the current manager finding out stopped or worried a real applicant (E-8, E-10). It is small once S-1 exists. |
| 6 | S-18 | Every document after S-8 runs through the workflow, so a recruiter must be able to see and unblock a stuck or held step. Built first, in Phase 0, as the orchestrator. |
| 7 | S-8 | A rejected .docx was a real barrier (E-18), and our proposal's upload-reliability measure depends on it. |
| 8 | S-15 | No file reaches a recruiter or a later stage unscanned (A-10). Small once S-8 exists. |
| 9 | S-17 | S-16 needs each application's jurisdiction, which comes from offices (A-8). Small: one table and seed data. |
| 10 | S-16 | UK and EU candidates' data must be handled under UK or EU GDPR (A-8, A-9), and redaction keeps identifiers away from the LLM before S-4 runs. Rules only; the LLM classifier is below the line. |
| 11 | S-4 | Hiring managers lose evenings mapping resumes to requirements (E-11, E-13), and S-3 needs its scores. |
| 12 | S-3 | It directly addresses bad keyword shortlists (E-12) and carries our proposal's ranking invariant and accuracy measure. |
| 13 | S-9 | Applicants wonder whether their data stays on file (E-20), and right to erasure is a committed proposal scope item. |
| **— cut line —** | | |
| 14 | S-10 | Below the line: blocked by Q-4. |
| 15 | S-14 | Below the line: only one interviewee mentioned unusual formats (E-19), and that company sends them back to HR instead of reading them. Split out of the proposal's "Apply with documents" scope item. |
| 16 | S-13 | Below the line: needs a feedback process the interviews did not describe. |
| 17 | S-11 | Below the line: useful (E-15), but S-3's ranked list covers most of the need. |
| 18 | S-12 | Below the line: rests only on A-7, so it moved below the line ahead of the proposal's Milestone 2 accuracy check (see Deliverable 1). |
| 19 | S-19 | Added 2026-12-01 after the final build, at the product owner's request (ap3478); built although below the line, because it rests on no open question and reuses S-18's tables. |

Also below the line, inside above-the-line stories: the LLM PII classifier and Presidio in S-16, OCR in the extraction agent (S-14), and the explanation agent (S-12). If time runs short, cut first the special-category flags in S-16 (keep the notice and redaction), then the ClamAV call in S-15 (keep the structural checks).
