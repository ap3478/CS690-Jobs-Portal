# Agent design doc AG-4: Warden (compliance)

**Stories:** S-16 (and S-17 for the jurisdiction). **Owner:** Aditya. **LLM:** rules only above the line; LLM classifier is a stretch.
**Status:** built 2026-11-15; AC-24 and AC-25 pass; AC-27 passes since 2026-11-16, when Scout was built. Contract tests in `tests/agents/test_ag4_compliance.py`; migration 0010. Gap-checked 2026-11-15: `AG-4-gap-check-reply.md`, `AG-4-gap-adjudication.md`. Source: `docs/plans/implementation_plan_v2.md` §4.2, corrected against official texts on 2026-11-15. No legal review was done (A-9). Every rule cites `docs/design/compliance-sources.md` (L-n = legislation, G-n = official guidance).

## 1. Problem
The company has a US headquarters and UK and EU offices (A-8). UK and EU candidates' personal data must be handled under UK GDPR with the DPA 2018, or EU GDPR, and no stage should send identifiers or special-category data to an LLM (E-20, A-9).

## 2. Scope
The fourth step of the document workflow, after Scribe (S-8 D5): for each extracted document, check the application's privacy-notice acknowledgement, redact direct identifiers, find and redact or flag special-category and risky data per the application's frozen jurisdiction profile, set the retention date, and set whether an LLM may be used. S-17 decides and freezes the jurisdiction and takes the acknowledgement at apply time; Warden only reads them.

## 3. Non-goals
- No legal advice. The profiles encode only what the cited sources say; anything else is marked as a company choice.
- Not built, but required before a real launch and named in the report: a legitimate interests assessment (G-2), a DPIA (Art 35(1), L-1/L-2), an appropriate policy document for UK special-category data (DPA 2018 Sch 1 para 39, L-3), processor contracts (Art 28(3)), and the transfer documents (§6 R8).
- No decision on the application (architecture R7): `reject` and `needs_review` stop or pause the document's run, never change the application's stage.
- No LLM classifier, no Presidio (D2), no image analysis: photos are not in the extracted text (§6 R6).
- No skill extraction or its rules fallback (Scout, AG-5; AC-27 checks Scout).

## 4. Interface
**Built on:** the agent contract (`run(input, ctx) -> AgentResult`, synchronous; `ok`, `retry`, `reject`, `needs_review`; AG-1 §4); the Conductor (a `needs_review` pauses the run until a recruiter approves or refuses it, `architecture.md` R4; S-18 shows it); the `documents` table (S-8 §5); S-17's frozen application columns and `jobsboard.compliance.jurisdiction.Jurisdiction` (an Enum); `postings.closed_at` (S-6); Alembic migrations.

`jobsboard.agents.compliance.ComplianceAgent`, `name = "compliance"`.
- Input `ComplianceInput`: `document_id`, `application_id`, `text` (Scribe's normalized text). The Conductor builds it from the `extraction` and `security_scan` outputs (D4 of `architecture.md`).
- Output `ComplianceResult`: `document_id`, `application_id`, `jurisdiction: Jurisdiction`, `redacted_text: str`, `findings: list[Finding]`, `retention_until: date | None`, `llm_allowed: bool`. `Finding{kind, action}`; kinds and actions in §6.
- Warden reads the application's frozen `jurisdiction`, `compliance_profile_version` and `notice_ack_at`, the applicant's `display_name` and the posting's `closed_at` (read-only); it never calls `resolve()` again.
- `jobsboard.compliance.profiles`: `Profile` (frozen dataclass: `jurisdiction`, `version`, and per rule an action and its source IDs) and `PROFILES: dict[(version, Jurisdiction), Profile]`. Only `"2026-11-15"` exists; when a rule changes a new version is added and old ones are kept, so a frozen application always finds its profile.
- `jobsboard.compliance.detect`: the pure detection functions of §6 (no I/O), unit-tested on their own.
- Retention settings `RETENTION_DAYS_UK`, `RETENTION_DAYS_EU`, `RETENTION_DAYS_OTHER` in `settings.py`, each 180 (A-15). LLM providers: setting `LLM_PROVIDERS` (none configured, Q-13), each with a `uk_eu_approved` flag.

## 5. Data
Migration: `documents.redacted_text` (text); table `compliance_findings` (`id`, `document_id` foreign key `ON DELETE CASCADE`, `kind`, `action`, `created_at`; kind and action only: never the matched value, never a position); `applications.retention_until` (date, null until the posting closes) and `applications.llm_allowed` (boolean). `lawful_basis` is recorded by S-17 at apply time, not by Warden.

A re-run replaces the document's findings in one transaction. `retention_until` and `llm_allowed` depend only on the application (jurisdiction, posting, settings), so every document of the application writes the same values. When a posting closes later, S-6's close also sets `retention_until` for its applications (a small S-6 change in AG-4's build).

## 6. Rules
| Rule | What the agent does | UK | EU | OTHER | Source |
| --- | --- | --- | --- | --- | --- |
| **R1** Jurisdiction (S-17) | `GB` → UK; 27 EU states plus IS, LI, NO → EU; other → OTHER; missing → EU. Stricter of the applicant's and the posting's office (EU = UK > OTHER; UK vs EU → the posting's). Frozen at apply time, never lowered (AC-28 to AC-30). | ✓ | ✓ | ✓ | Art 3(1), L-1/L-2: the law applies to processing "in the context of the activities of an establishment" in the UK or EU, so the office decides. Fail-safe and stricter-of are company choices. |
| **R2** Lawful basis | `lawful_basis = "legitimate_interests"` (Art 6(1)(f)), recorded on the application by S-17 at apply time. Never consent. The UK "recognised legitimate interests" basis (Art 6(1)(ea)) is not used: its listed purposes do not include recruitment. | ✓ | ✓ | recorded | Art 6(1)(f), L-1/L-2; Recital 43, L-1; G-1 para 21; G-2 three-part test |
| **R3** Privacy notice | `reject`, reason `"no_notice"`, when the application has no `notice_ack_at` (only rows made before S-17); the run stops, the application is untouched. S-17 blocks applying without it (AC-26) and writes the notice. The notice names the controller (the posting office's legal entity) and contact details, purposes, lawful basis and the legitimate interests, recipients (HQ, LLM provider), transfers and their basis, the retention period, and that skills are extracted automatically while a recruiter makes every decision. | ✓ | ✓ | ✓ (same notice) | Art 13(1)(a),(c),(d),(e),(f) and 13(2)(a),(f), L-1/L-2. Making acknowledgement mandatory is a company choice: Art 13 requires giving the notice, not an acknowledgement. |
| **R4** Direct identifiers | Remove name, email, phone, postal address, date of birth, national ID numbers and personal profile URLs from `redacted_text` (AC-24, AC-25); detection in §6.1. No finding is recorded for these, except date of birth under R6. | ✓ | ✓ | ✓ | Art 5(1)(c) minimisation; Art 25(1) "such as pseudonymisation", L-1/L-2 |
| **R5** Special-category and criminal-offence data | Detect the Art 9(1) categories (racial or ethnic origin, political opinions, religious or philosophical beliefs, trade union membership, genetic data, biometric data for unique identification, health, sex life or sexual orientation) and Art 10 data. UK and EU: redact the line, finding action `redacted`, then `needs_review` (AC-24; A-17: every R5 finding is held). OTHER: finding action `flagged`, text kept, run continues (AC-25). Never used in scores. | redact + review | redact + review | flag only | Art 9(1), Art 10, L-1/L-2; DPA 2018 Sch 1, L-3; G-5 notes recruitment data may include "health, diversity, or criminal convictions" |
| **R6** Age, photo, marital status | Redact date of birth, age and marital status. UK and EU also record a finding (action `redacted`); they never hold for review (A-17). Photos are not in the extracted text, so nothing is detected; the original file is seen only by recruiters. | ✓ | ✓ | redact | **Company choice** under Art 5(1)(c) minimisation. These are not Art 9 data: a photo is not "systematically" special-category (Recital 51) and is biometric only after "specific technical processing" (Art 4(14)). |
| **R7** Retention | `retention_until` = the UTC date of the posting's `closed_at` + `RETENTION_DAYS_<jurisdiction>` (180 each, A-15); `None` while the posting is open. The period appears in the notice (S-17 R4). | ✓ | ✓ | ✓ | Art 5(1)(e) storage limitation; Art 13(2)(a), L-1/L-2; DPA 2018 Sch 1 para 39(b), L-3. The law sets no number (Q-10). |
| **R8** LLM and transfers | `llm_allowed` is true for UK and EU only if a provider in `LLM_PROVIDERS` is marked `uk_eu_approved` (AC-27); for OTHER, true if any provider is configured; otherwise false. Findings never change it. The flag `uk_eu_approved` is set only after checking the processor contract and transfer basis outside the code: it must have a processor contract and, if outside the UK or EU, a transfer basis. EU → US: the Data Privacy Framework only for participating US companies, else EU SCCs. UK → US: the UK Extension to the DPF, else the UK IDTA or the UK Addendum. OTHER: any configured provider. | ✓ | ✓ | any | Art 28(3); Arts 45, 46(2)(c), L-1; Art 46(2)(c),(d), L-2; G-4; G-6 (Decision 2023/1795); G-7 (Decision 2021/914) |
| **R9** Human decision | Never sets a stage or rejects an applicant. A recruiter makes every decision, and must be able to see the full application, not only the score, so the involvement is meaningful. | ✓ | ✓ | ✓ | EU Art 22(1), Recital 71, L-1; UK Arts 22A(1)(a), 22B, 22C, L-2 (in force 5.2.2026, L-4) |
| **R10** Idempotent | If the document already has `redacted_text` for the same profile version, return the stored result; otherwise the same text and profile version give the same output. | ✓ | ✓ | ✓ | — |

### 6.1 Detection (D2: rules only), in order R4, R6, R5
Text is matched case-insensitively; replacements are typed tokens, and offsets are not kept.
- **Name:** the applicant's `display_name` and each of its parts of 3 or more letters, as whole words → `[NAME]`. Other people's names (referees) are not detected: a known gap, named in the report.
- **Email** (`local@domain.tld`) → `[EMAIL]`. **Profile URLs** (`linkedin.com/in/…`, `github.com/…`, other `http(s)://` personal sites) → `[URL]`.
- **Phone:** a run of 9 to 15 digits, optionally starting with `+`, allowing spaces, dots, dashes and parentheses (covers `+44 20 7946 0958`, `(555) 123-4567`, `087 123 4567`) → `[PHONE]`.
- **Postal address:** a line holding a UK postcode, an Irish Eircode, or a US state code with a 5-digit ZIP, or starting with a house number followed by a street word (Street, St, Road, Rd, Avenue, Ave, Lane, Drive, Way) → the whole line becomes `[ADDRESS]`. Free-form addresses are a known gap.
- **National ID:** UK National Insurance number, US Social Security number, Irish PPS number → `[NATIONAL ID]`.
- **Date of birth:** only when labelled (`DOB`, `D.O.B.`, `Date of birth`, `Born`): the rest of that line → `[DATE OF BIRTH]`; finding `date_of_birth` (UK, EU). Unlabelled dates are left alone.
- **Age:** `Age: 34`, `34 years old` → `[AGE]`; finding `age` (UK, EU). **Marital status:** a line labelled `Marital status`, `Family status` or `Civil status`, or starting `Married` / `Divorced` / `Widowed` / `Single` → `[MARITAL STATUS]`; finding `marital_status` (UK, EU).
- **Special category and criminal offence (R5):** keyword lists per kind in `profiles.py`, written by the build task and reviewed by Aditya in its PR. Kinds: `health`, `racial_or_ethnic_origin`, `political_opinions`, `religious_or_philosophical_beliefs`, `trade_union_membership`, `genetic`, `biometric`, `sex_life_or_sexual_orientation`, `criminal_offence`. A match redacts the whole line → `[SPECIAL CATEGORY]` (UK, EU). False positives ("Health informatics") are redacted and held: a recruiter sees the full original on review (R9) and decides.
- **Actions:** `redacted` (the text was removed) or `flagged` (recorded only, OTHER's R5).

## 7. Edge cases
- A Norwegian (EEA) applicant (EU profile); a US employee applying to a Dublin posting (EU).
- A phone number written with spaces or a `+44` prefix; a date of birth written "DOB: 3 March 1990".
- A skill that looks like a sensitive word ("Health informatics"): flagged for review, not silently dropped.
- An employee moved to another office after applying (R1, AC-29).
- A resume photo: redacted under R6, not treated as biometric data.

## 8. Decisions (D) and open questions (OQ)
- D1. UK and EU profiles stay separate. They already differ: the UK replaced Art 22 with Arts 22A–22D (L-4) and added Art 6(1)(ea), and the UK omitted Art 88 (employment rules).
- D2. Detection is regex and keyword rules first; Presidio or an LLM classifier only below the line.
- D3. If time runs short, R5 is cut first (keep R3 and R4).
- D4. The legitimate interests assessment (purpose, necessity, balancing; G-2) is a short written document in `docs/compliance/` before Phase 2. It is the team's own assessment for the fictional company.
- D5. Detecting and redacting special-category data is itself processing. In the UK that needs an Art 9(2) condition plus a DPA 2018 Sch 1 condition (para 1, employment) and an appropriate policy document (para 39). The project names this as a pre-launch step, not built.
- D6. A DPIA (Art 35(1)) is named as a pre-launch step, because the system uses new technology to evaluate employees.
- D7. EU Member States may add employment rules under EU Art 88 (for example works-council consent in Germany). Named as a rollout risk only.
- D8 (A-15, A-16, A-17; decided by Aditya Pothuri 2026-11-15). Retention 180 days for every jurisdiction (answers Q-10). Transfer basis: Dublin EU SCCs, London UK IDTA, intra-group (answers Q-11). Every R5 finding holds UK and EU applications for review; R6 findings are recorded only (answers Q-15).
- D9. A `needs_review` pause is resolved on the workflow page: approve continues to Scout with the redacted text; refuse ends the run. Neither touches the stage.
- D10. R5 (all nine kinds) is in scope; D3's cut stays available if time runs short, decided by Aditya.
- OQ-2 (Q-13). Which LLM provider is `uk_eu_approved`? Default none. Stop and ask before changing it.

## 9. Acceptance tests
Written now, skipped until built; a team member removes the skips (AGENTS.md). `tests/test_s16_compliance.py`: AC-24 `test_ac24_uk_identifiers_and_health_redacted_and_held`, AC-25 `test_ac25_us_identifiers_redacted_health_flagged_only` (Warden); AC-26 `test_ac26_no_notice_not_submitted` (S-17); AC-27 `test_ac27_uk_no_approved_llm_uses_rules` (stays skipped until Scout, AG-5). `tests/test_s17_offices.py`: AC-28 to AC-30 (S-17). Build order: S-17 (AC-26, AC-28 to AC-30), then Warden (AC-24, AC-25). The build adds contract tests `tests/agents/test_ag4_compliance.py` (each detector, each profile, R3, R7, R8, R10) and a test that every profile rule's source IDs exist in `docs/design/compliance-sources.md`.
