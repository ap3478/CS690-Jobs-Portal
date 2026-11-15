# Agent design doc AG-4: Warden (compliance)

**Stories:** S-16 (and S-17 for the jurisdiction). **Owner:** Aditya. **LLM:** rules only above the line; LLM classifier is a stretch.
**Status:** designed only; new scope (`docs/proposal_followup.md`). Source: `docs/plans/implementation_plan_v2.md` §4.2, corrected against official texts on 2026-11-15. No legal review was done (A-9). Every rule cites `docs/design/compliance-sources.md` (L-n = legislation, G-n = official guidance).

## 1. Problem
The company has a US headquarters and UK and EU offices (A-8). UK and EU candidates' personal data must be handled under UK GDPR with the DPA 2018, or EU GDPR, and no stage should send identifiers or special-category data to an LLM (E-20, A-9).

## 2. Scope
For each extracted document: check the privacy-notice acknowledgement, redact direct identifiers, find and redact or flag special-category and risky data per the application's jurisdiction profile, set the retention date, and set whether an LLM may be used.

## 3. Non-goals
- No legal advice. The profiles encode only what the cited sources say; anything else is marked as a company choice.
- Not built, but required before a real launch and named in the report: a legitimate interests assessment (G-2), a DPIA (Art 35(1), L-1/L-2), an appropriate policy document for UK special-category data (DPA 2018 Sch 1 para 39, L-3), processor contracts (Art 28(3)), and the transfer documents (§6 R8).
- No decision on the application (architecture R7).

## 4. Interface
`jobsboard.agents.compliance.ComplianceAgent`, `name = "compliance"`.
- Input: `ExtractedText` plus the application (with frozen `jurisdiction` and `compliance_profile_version`).
- Output `ComplianceResult`: `jurisdiction: Literal["UK", "EU", "OTHER"]`, `redacted_text: str`, `findings: list[Finding{kind, action}]`, `retention_until: date | None`, `llm_allowed: bool`.
- `jobsboard.compliance.profiles`: `PROFILES: dict[Jurisdiction, Profile]`, one per jurisdiction, versioned. Each profile rule carries the source ID it rests on.
- `jobsboard.compliance.jurisdiction`: `resolve(applicant_office, posting_office) -> Jurisdiction` (S-17).

## 5. Data
Writes `documents.redacted_text`, `compliance_findings` (kind and action only, never the matched value), `applications.retention_until`, `applications.llm_allowed`.

## 6. Rules
| Rule | What the agent does | UK | EU | OTHER | Source |
| --- | --- | --- | --- | --- | --- |
| **R1** Jurisdiction (S-17) | `GB` → UK; 27 EU states plus IS, LI, NO → EU; other → OTHER; missing → EU. Stricter of the applicant's and the posting's office (EU = UK > OTHER; UK vs EU → the posting's). Frozen at apply time, never lowered (AC-28 to AC-30). | ✓ | ✓ | ✓ | Art 3(1), L-1/L-2: the law applies to processing "in the context of the activities of an establishment" in the UK or EU, so the office decides. Fail-safe and stricter-of are company choices. |
| **R2** Lawful basis | Record `lawful_basis = "legitimate_interests"` (Art 6(1)(f)). Never consent. The UK "recognised legitimate interests" basis (Art 6(1)(ea)) is not used: its listed purposes do not include recruitment. | ✓ | ✓ | recorded | Art 6(1)(f), L-1/L-2; Recital 43, L-1; G-1 para 21; G-2 three-part test |
| **R3** Privacy notice | `reject`, reason `"no_notice"`, when `notice_ack_at` is missing; the portal also blocks submit (AC-26). The notice names the controller (the posting office's legal entity) and contact details, purposes, lawful basis and the legitimate interests, recipients (HQ, LLM provider), transfers and their basis, the retention period, and that skills are extracted automatically while a recruiter makes every decision. | ✓ | ✓ | ✓ (same notice) | Art 13(1)(a),(c),(d),(e),(f) and 13(2)(a),(f), L-1/L-2. Making acknowledgement mandatory is a company choice: Art 13 requires giving the notice, not an acknowledgement. |
| **R4** Direct identifiers | Remove name, email, phone, postal address, date of birth and national ID numbers from `redacted_text` (AC-24, AC-25). | ✓ | ✓ | ✓ | Art 5(1)(c) minimisation; Art 25(1) "such as pseudonymisation", L-1/L-2 |
| **R5** Special-category and criminal-offence data | Detect the Art 9(1) categories (racial or ethnic origin, political opinions, religious or philosophical beliefs, trade union membership, genetic data, biometric data for unique identification, health, sex life or sexual orientation) and Art 10 data. UK and EU: redact, record a finding, `needs_review` (AC-24). OTHER: record a finding, run continues (AC-25). Never used in skills or scores in any profile. | redact + review | redact + review | flag only | Art 9(1), Art 10, L-1/L-2; DPA 2018 Sch 1, L-3; G-5 notes recruitment data may include "health, diversity, or criminal convictions" |
| **R6** Age, photo, marital status | Redact. UK and EU also record a finding. | ✓ | ✓ | redact | **Company choice** under Art 5(1)(c) minimisation. These are not Art 9 data: a photo is not "systematically" special-category (Recital 51) and is biometric only after "specific technical processing" (Art 4(14)). |
| **R7** Retention | `retention_until` = posting close date + `RETENTION_DAYS_<jurisdiction>`; `None` until the posting closes. The period must appear in the notice (R3). | ✓ | ✓ | ✓ | Art 5(1)(e) storage limitation; Art 13(2)(a), L-1/L-2; DPA 2018 Sch 1 para 39(b), L-3. The law sets no number (Q-10). |
| **R8** LLM and transfers | `llm_allowed` is true for UK and EU only if a provider marked `uk_eu_approved` is configured (AC-27): it must have a processor contract and, if outside the UK or EU, a transfer basis. EU → US: the Data Privacy Framework only for participating US companies, else EU SCCs. UK → US: the UK Extension to the DPF, else the UK IDTA or the UK Addendum. OTHER: any configured provider. | ✓ | ✓ | any | Art 28(3); Arts 45, 46(2)(c), L-1; Art 46(2)(c),(d), L-2; G-4; G-6 (Decision 2023/1795); G-7 (Decision 2021/914) |
| **R9** Human decision | Never sets a stage or rejects an applicant. A recruiter makes every decision, and must be able to see the full application, not only the score, so the involvement is meaningful. | ✓ | ✓ | ✓ | EU Art 22(1), Recital 71, L-1; UK Arts 22A(1)(a), 22B, 22C, L-2 (in force 5.2.2026, L-4) |
| **R10** Idempotent | Same text and profile version give the same output. | ✓ | ✓ | ✓ | — |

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
- OQ-1 (Q-10). Retention days per jurisdiction. The law sets none. Do not invent a value. Stop and ask.
- OQ-2 (Q-13). Which LLM provider is `uk_eu_approved`? Default none. Stop and ask before changing it.
- OQ-3 (Q-15). Which findings need review and which are redacted automatically? Build only the two in AC-24 until answered. Stop and ask.
- OQ-4 (Q-11). Which transfer basis each office uses (shown in the notice). Do not build anything that depends on this. Stop and ask.

## 9. Acceptance tests
`tests/test_s16_compliance.py` (not yet written): AC-24 `test_ac24_uk_identifiers_and_health_redacted_and_held`, AC-25 `test_ac25_us_identifiers_redacted_health_flagged_only`, AC-26 `test_ac26_no_notice_not_submitted`, AC-27 `test_ac27_uk_no_approved_llm_uses_rules`. `tests/test_s17_offices.py`: AC-28 to AC-30. Table tests for all 30 EEA codes and GB. A test checks every profile rule names a source ID.
