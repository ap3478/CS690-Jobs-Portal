# Agent design doc AG-4: Compliance

**Stories:** S-16 (and S-17 for the jurisdiction). **Owner:** Aditya. **LLM:** rules only above the line; LLM classifier is a stretch.
**Status:** designed only; new scope (`docs/proposal_followup.md`). Source: `docs/plans/implementation_plan_v2.md` §4.2. No legal review was done (A-9).

## 1. Problem
The company has a US headquarters and UK and EU offices (A-8). UK and EU candidates' personal data must be handled under UK GDPR (with DPA 2018) or EU GDPR, and no stage should send identifiers or special-category data to an LLM (E-20, A-9).

## 2. Scope
For each extracted document: check the privacy-notice acknowledgement, redact direct identifiers, find and redact or flag special-category and risky data per the application's jurisdiction profile, set the retention date, and set whether an LLM may be used.

## 3. Non-goals
- No legal advice: profiles encode the plan's reading, checked before the report against current ICO and EDPB guidance.
- No transfer assessment, DPIA, or data processing agreement (named as limits in the report).
- No decision on the application (R7 in the architecture doc).

## 4. Interface
`jobsboard.agents.compliance.ComplianceAgent`, `name = "compliance"`.
- Input: `ExtractedText` plus the application (with frozen `jurisdiction` and `compliance_profile_version`).
- Output `ComplianceResult`: `jurisdiction: Literal["UK", "EU", "OTHER"]`, `redacted_text: str`, `findings: list[Finding{kind, action}]`, `retention_until: date | None`, `llm_allowed: bool`.
- `jobsboard.compliance.profiles`: `PROFILES: dict[Jurisdiction, Profile]`, one per jurisdiction, versioned.
- `jobsboard.compliance.jurisdiction`: `resolve(applicant_office, posting_office) -> Jurisdiction` (S-17).

## 5. Data
Writes `documents.redacted_text`, `compliance_findings` (kind and action only, never the matched value), `applications.retention_until`, `applications.llm_allowed`.

## 6. Rules
- **R1 (jurisdiction, S-17).** `GB` → UK; the 27 EU states plus IS, LI, NO → EU; any other country → OTHER; missing or unknown → EU. The stricter of the applicant's office and the posting's office wins (EU = UK > OTHER; UK vs EU → the posting's). Frozen at apply time and never lowered (AC-28 to AC-30).
- **R2 (notice).** No `notice_ack_at` → `reject`, reason `"no_notice"` (all profiles). The portal also blocks submit without it (AC-26).
- **R3 (identifiers).** Name, email, phone, postal address, date of birth and national ID numbers are removed from `redacted_text` in every profile (AC-24, AC-25).
- **R4 (special category, Art. 9 and 10).** Health, religion, ethnicity, union membership, sex life or orientation, biometrics, criminal-offence data: UK and EU → redacted and flagged, `needs_review`; OTHER → flagged only, run continues (AC-24, AC-25). Never used in skills or scores in any profile.
- **R5 (age, photo, marital status).** UK and EU → redacted and flagged; OTHER → redacted.
- **R6 (retention).** `retention_until` = posting close date + `RETENTION_DAYS_<jurisdiction>`; `None` until the posting closes.
- **R7 (LLM).** UK and EU: `llm_allowed` is true only if a provider marked `uk_eu_approved` is configured (AC-27). OTHER: true if any provider is configured.
- **R8 (idempotent).** Same text and profile version give the same output.

## 7. Edge cases
- A Norwegian (EEA) applicant (EU profile); a US employee applying to a Dublin posting (EU).
- A phone number written with spaces or a `+44` prefix; a date of birth written "DOB: 3 March 1990".
- A skill that looks like a sensitive word ("Health informatics"): flagged for review, not silently dropped.
- An employee moved to another office after applying (R1, AC-29).

## 8. Decisions (D) and open questions (OQ)
- D1. UK and EU profiles are the same today but stay separate, so a post-Brexit change is a config change.
- D2. Detection is regex and keyword rules first; Presidio or an LLM classifier only below the line.
- D3. If time runs short, R4 is cut first (keep R2 and R3).
- OQ-1 (Q-10). Retention days per jurisdiction. Do not invent a value. Stop and ask.
- OQ-2 (Q-13). Which LLM provider is `uk_eu_approved`? Default none. Stop and ask before changing it.
- OQ-3 (Q-15). Which findings need review and which are redacted automatically? Build only the two in AC-24 until answered. Stop and ask.
- OQ-4 (Q-11). Which transfer basis each office uses (shown in the notice). Do not build anything that depends on this. Stop and ask.

## 9. Acceptance tests
`tests/test_s16_compliance.py` (not yet written): AC-24 `test_ac24_uk_identifiers_and_health_redacted_and_held`, AC-25 `test_ac25_us_identifiers_redacted_health_flagged_only`, AC-26 `test_ac26_no_notice_not_submitted`, AC-27 `test_ac27_uk_no_approved_llm_uses_rules`. `tests/test_s17_offices.py`: AC-28 to AC-30. Table tests for all 30 EEA codes and GB.
