# 3. Evidence log

Scheme from Assignment 3. **E** = something a real interviewee said or described. **A** = an assumption our team is making that the interviews did not establish. **Q** = an open question that must be answered before a related decision is settled.

Status: **Observed** (a specific past event someone described), **Stated** (a rule or fact someone asserted), **Assumption** (A entries), **Open** (Q entries).
Sources are interview paragraphs in `docs/interviews/INT-0n.md`. No entry cites an AI model, a synthetic user, or the compliments and predictions list.

Counts: 24 E, 7 A, 9 Q.

Owners: **AP** = Aditya Pothuri (Project Lead), **KV** = Ketan Verma (Tech Lead), **AE** = Abraham Eapen (QA & DevOps Lead).

## E entries

| ID | Claim | Source | Status | Owner |
| --- | --- | --- | --- | --- |
| E-1 | After applying for an internal role, the applicant's portal showed only "Submitted" the whole time; she waited about five weeks before anyone contacted her. | INT-05:P08 | Observed | AP |
| E-2 | After three weeks without an update, the applicant messaged the recruiter on Teams; the recruiter had to check with the hiring manager, and the applicant felt awkward chasing colleagues. | INT-05:P09 | Observed | AP |
| E-3 | The applicant had two interviews, then heard nothing for three weeks, then got a short rejection email. | INT-05:P03 | Observed | AP |
| E-4 | The rejection was the generic template that external candidates get, with no feedback; she got pointers only by asking the hiring manager personally. | INT-05:P11 | Observed | AP |
| E-5 | A recruiter's weekly pipeline report took about 2.5 hours on a weekend, because ATS stages were wrong for about a third of candidates and had to be fixed by hand in a spreadsheet. | INT-01:P07 | Observed | AE |
| E-6 | For a compliance audit, the ATS export did not separate withdrawn candidates from rejected ones; the director and a coordinator spent about 30 hours cleaning it and submitted on the deadline day. | INT-02:P06 | Observed | AE |
| E-7 | The recruiter keeps a spreadsheet tab per req tracking who was contacted, when, and the next step, because the ATS pipeline view does not show who she owes a follow-up today. | INT-01:P05 | Stated | AP |
| E-8 | The applicant told her current manager the week she applied, because she worried the manager would hear it elsewhere; she still does not know whether the system notifies managers, and there was no guidance on it. | INT-05:P07, INT-05:P10 | Observed | AP |
| E-9 | By process, the applicant's current manager is not automatically informed; the manager is told only after the candidate is shortlisted for the offer. | INT-04:P12 | Stated | AP |
| E-10 | Last spring the applicant did not apply for a role she liked, because the posting did not say whether it was open to her level or location, and the slow process and risk with her manager did not seem worth it. | INT-05:P12 | Observed | AP |
| E-11 | A hiring manager screened about 60 resumes over two evenings; about 3 had real [domain] trading-system work, and 1 had written [the niche database language]. He fell behind on sprint work. | INT-03:P03 | Observed | KV |
| E-12 | The recruiter screened on keywords and years of experience; the hiring manager rejected 5 of the recruiter's 8 picks because many had no trading exposure, and the job description was old. | INT-03:P05 | Observed | KV |
| E-13 | The slowest part of screening is judging how a candidate's experience maps to the role, especially for internal candidates whose transferable experience does not overlap the job description word for word. | INT-04:P06 | Stated | KV |
| E-14 | Minimum requirements are defined by technical or core skills; a borderline candidate met the technical minimum but fell short on soft skills, and the hiring manager moved ahead with them. | INT-04:P07 | Observed | KV |
| E-15 | The hiring manager keeps a personal Excel sheet of candidates and scores because the hiring system shows one candidate at a time and cannot compare them side by side. | INT-03:P08 | Stated | KV |
| E-16 | The posting was a PDF on the intranet, and its Apply link went to the external careers site, so the details lived in two places. | INT-05:P04 | Observed | AP |
| E-17 | The applicant could not use the portal on her phone; on her laptop she had to create a separate candidate account although she is an employee, and retype her work history. | INT-05:P05 | Observed | AE |
| E-18 | The portal rejected the applicant's .docx resume, so she exported it from Google Docs to PDF; there was nowhere to point to internal projects. | INT-05:P06 | Observed | AE |
| E-19 | In the hiring manager's company the portal accepts only PDF or Word files; for a resume in an unusual format, they ask HR to get it in a proper format. | INT-04:P08 | Stated | AE |
| E-20 | After her rejection, the applicant wondered whether her application stays on file or whether other hiring managers can see it; she found no information and let it go. | INT-05:P13 | Observed | AE |
| E-21 | Late interviewer feedback cost time and candidates: two interviewers submitted scorecards a week late after three reminders and the candidate accepted another offer (INT-01:P03); a hiring manager chased two panelists for three days (INT-03:P06). | INT-01:P03, INT-03:P06 | Observed | AP |
| E-22 | Buying the last recruiting tool needed the head of people, IT security review (a SOC 2 report and an SSO integration), and procurement; it took 14 weeks from first demo to go-live. | INT-02:P05 | Observed | KV |
| E-23 | An AI sourcing tool was cancelled after two months because it was built for tech hiring and did not sync with the ATS, so recruiters had to re-enter every candidate. | INT-02:P02 | Observed | KV |
| E-24 | A hiring manager sent HR a candidate's resume and a reference letter explaining the fit; HR later rejected the candidate for [an eligibility requirement]. | INT-04:P13 | Observed | KV |

## A entries

| ID | Claim | Source | Status | Owner |
| --- | --- | --- | --- | --- |
| A-1 | We assume the pipeline stages are Applied → Screened → Interview → Offer, plus Rejected (from our proposal). No interviewee listed their stage names; INT-04:P03 and INT-04:P05 describe HR screen → hiring-manager interview → offer, which fits but does not confirm the names. | Team | Assumption | AP |
| A-2 | We assume a recruiter moves an applicant forward one stage at a time, or to Rejected from any open stage, and never skips or moves backward. No interviewee described skipping or reversing a stage. | Team | Assumption | AP |
| A-3 | We assume Rejected is final: once rejected, an application never moves again. No interviewee described reopening a rejected application. | Team | Assumption | AP |
| A-4 | We assume simple role-based accounts (Recruiter, Applicant) without SSO are acceptable for this project, although INT-02:P05 shows a real security review asked for SSO. | Team | Assumption | KV |
| A-5 | We assume "meets minimum" means the applicant's skills include every required skill on the posting, matched by name after trimming and ignoring case. INT-04:P07 shows hiring managers sometimes move ahead with candidates who fall short on non-technical skills. | Team | Assumption | KV |
| A-6 | We assume resumes and supporting documents are in English (from our proposal). | Team | Assumption | AE |
| A-7 | We assume recruiters would read and trust a short machine-written explanation of an applicant's fit. No interviewee described using one; INT-04:P13 describes a hiring manager writing their own reference letter. | Team | Assumption | KV |
| A-8 | We assume the company is a global employer with its headquarters in the US and offices in the UK and the EU, each office a separate legal entity. An employee's work country comes from their office, set by HR, never from IP address or resume text. Decided by Aditya Pothuri on 2026-11-15 for the agent workflow redesign; no interviewee described a multi-country employer. | Team | Assumption | AP |
| A-9 | We assume internal recruitment processing for UK and EU candidates rests on legitimate interests, with a privacy notice the applicant must acknowledge, and not on consent (employee consent is rarely freely given). No legal review was done. The rules cite official texts only (EU GDPR on EUR-Lex, UK GDPR and DPA 2018 on legislation.gov.uk, ICO, EDPB and European Commission pages), listed in `docs/design/compliance-sources.md` as read on 2026-11-15; re-check them before the final report. | Team | Assumption | AP |
| A-10 | We assume uploaded files can carry malware or active content (DOCX macros, PDF JavaScript), so no person or later stage may read a file until it has been scanned. No interviewee raised this; it comes from the team's review of the upload path. | Team | Assumption | AE |
| A-11 | We assume the fit score weights required skills 0.7 and preferred skills 0.3, tuned only on a separate 2 to 3 posting set and never on the accuracy test set. | Team | Assumption | KV |
| A-12 | We assume each uploaded file may be at most 10 MB (`MAX_UPLOAD_MB` = 10, counted as 10 MiB = 10,485,760 bytes), the limit in our proposal. A larger file is refused before it is stored. No interviewee gave a limit; decided by Aditya Pothuri on 2026-11-15. | Team (proposal) | Assumption | AP |
| A-13 | We assume an employee may apply to a posting only once: a second application to the same posting is refused, whatever the first one's stage, including Rejected. No interviewee covered applying twice (S-1 OQ-4); decided by Aditya Pothuri on 2026-11-15. | Team | Assumption | AP |
| A-14 | We assume uploads are refused while file storage is full (the 2 GiB total cap), and that one admin address (`ALERT_EMAIL_TO`) is emailed when storage reaches 80% (at most once a day) and when it is full (at most once an hour). No interviewee covered this; decided by Aditya Pothuri on 2026-11-15. | Team | Assumption | AP |
| A-15 | We assume applications are kept for 180 days after their posting closes, for UK, EU and other applicants alike (`RETENTION_DAYS_UK`, `_EU`, `_OTHER` = 180). The law sets no number; this answers Q-10. Decided by Aditya Pothuri on 2026-11-15. | Team | Assumption | AP |
| A-16 | We assume the fictional company transfers UK and EU applicants' data to its US headquarters under an intra-group agreement: EU Standard Contractual Clauses for the Dublin office and the UK International Data Transfer Agreement for the London office. A real company's Legal would decide; this answers Q-11 for the project. Decided by Aditya Pothuri on 2026-11-15. | Team | Assumption | AP |
| A-17 | We assume every special-category (Art 9) and criminal-offence (Art 10) finding holds a UK or EU application for a person's review, while age, photo and marital status are redacted and recorded only; applicants under the other profile are never held. This answers Q-15. Decided by Aditya Pothuri on 2026-11-15. | Team | Assumption | AP |
| A-18 | We assume applicants with equal fit scores in the ranked list are ordered by when they applied, earliest first, then by application id, so the order never changes between views. This answers Q-6. Decided by Aditya Pothuri on 2026-11-16. | Team | Assumption | AP |
| A-19 | We assume applicants see plain-language labels for their application's stage: Applied → Received, Screened → Under review, Interview → Interviewing, Offer → Offer stage, Rejected → Not progressing (`APPLICANT_STAGE_LABELS`). This answers Q-1's first part. Decided by Aditya Pothuri on 2026-11-16. | Team | Assumption | AP |
| A-20 | We assume a rejection is visible to the applicant as soon as the recruiter moves the application to Rejected, together with the last stage reached and the posting's recruiter (name and work email) as the contact for feedback; every stage move also sends the applicant an in-app notice. This answers Q-1's second part. Decided by Aditya Pothuri on 2026-11-16. | Team | Assumption | AP |
| A-21 | We assume an application can be withdrawn by the applicant (their own) or by a recruiter, from Applied, Screened, Interview or Offer; Withdrawn is final and never reopened; the applicant sees the label "Withdrawn" and gets an in-app notice. A declined offer is recorded as Withdrawn. This answers Q-4 and the "declined" half of Q-3. Decided by Aditya Pothuri on 2026-11-16. | INT-02:P06, INT-05:P15 | Assumption | AP |
| A-22 | We assume sign-in is refused for 15 minutes after 3 failed attempts in a row for one email address (counted per account, for both the portal and the API, unknown addresses included), and the person is told "Too many attempts. Try again in N minutes." Decided by Aditya Pothuri on 2026-11-17. | Portal review 2026-11-17 (LEDGER 72, 73) | Assumption | AP |
| A-23 | We assume an agent is **down** when its last 5 attempts in the last 60 minutes all failed (retried) or a service it needs is down; **degraded** when 20% or more of its attempts in that window failed or a due job has waited more than 5 minutes; and **idle** with no attempts in the window. ClamAV is pinged with a 2-second timeout. All are settings (S-19 R4). Decided by the product owner (ap3478) on 2026-12-01. | Product owner, project thread 2026-12-01 (LEDGER 95) | Assumption | ap3478 |

## Q entries

| ID | Claim | Source | Status | Owner |
| --- | --- | --- | --- | --- |
| Q-1 | Which stage names should an applicant see: every internal stage (Screened, Interview), or a coarser status? When does a rejection become visible to them? | INT-05:P08, INT-05:P11 | Answered (A-19, A-20, 2026-11-16) | AP |
| Q-2 | **Disagreement:** INT-04:P10 says internal candidates can track progress in the system, but INT-05:P08 says the portal showed only "Submitted" the whole time. Which is typical, and what exactly can applicants see today? | INT-04:P10, INT-05:P08 | Answered by the design (A-19; the conflicting evidence stays recorded), 2026-11-16 | AP |
| Q-3 | What happens to an application at Offer when the offer is declined or rescinded: does it move to Rejected, to a new stage, or stay at Offer? | Team | Open for a rescinded offer; a declined offer is answered by A-21 (2026-11-16) | AP |
| Q-4 | Who can set an application to Withdrawn (the applicant, the recruiter, or both), and can a withdrawn application be reopened? | INT-02:P06, INT-05:P15 | Answered (A-21, 2026-11-16) | AE |
| Q-5 | Can a recruiter override the "Does not meet minimum" flag for an applicant with transferable experience, and should an overridden applicant then rank with those who meet the minimum? | INT-04:P06, INT-04:P07 | Open | KV |
| Q-6 | How should applicants with equal fit scores be ordered in the ranked list? | Team | Answered (A-18, 2026-11-16) | KV |
| Q-7 | At which stage, if any, should the system tell the applicant's current manager, and who triggers it? | INT-04:P12, INT-05:P10 | Open | AP |
| Q-8 | Who approves a new hiring tool at our target companies, and is SSO required before go-live? | INT-02:P05 | Open | KV |
| Q-9 | Should a skill synonym count as a match for a required skill (for example "Postgres" for "PostgreSQL", or "Word" for "Microsoft Word")? | INT-03:P03 | Open | KV |
| Q-10 | How long is an application kept after its posting closes, for UK (`RETENTION_DAYS_UK`), EU (`RETENTION_DAYS_EU`) and other (`RETENTION_DAYS_OTHER`) candidates? | Team (A-8) | Answered (A-15, 2026-11-15) | AP |
| Q-11 | Which transfer basis does each UK and EU office use for data reaching the US headquarters (EU-US Data Privacy Framework and UK Extension, EU SCCs, or UK IDTA/Addendum)? | Team (A-8) | Answered (A-16, 2026-11-15) | AP |
| Q-12 | May a recruiter or hiring manager outside the candidate's jurisdiction open the original resume file before the candidate reaches Interview? The plan's default is no (redacted text only). | Team (A-8) | Open | AP |
| Q-13 | Which LLM provider, if any, counts as `uk_eu_approved` (has a data processing agreement and an accepted region or transfer basis)? The default is none, so UK and EU candidates use the rules extractor. | Team (A-8, A-9) | Open | KV |
| Q-14 | When the security scan refuses a file, who is told: only the applicant, or the recruiter too? | Team (A-10) | Open | AE |
| Q-15 | Which compliance findings must a person review, and which are redacted automatically without review? | Team (A-9) | Answered (A-17, 2026-11-15) | AP |
| Q-16 | May recruiters and hiring managers apply to postings themselves, as employees, and if so who handles their application? (S-7 OQ-1; until answered, only the applicant role may apply.) | Team | Open | AP |
