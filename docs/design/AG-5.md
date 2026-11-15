# Agent design doc AG-5: Scout (skill extraction)

**Story:** S-4. **Owner:** Ketan. **LLM:** yes, with a rules fallback.
**Status:** designed only. Contract: `docs/design/architecture.md` §4.1.

## 1. Problem
Hiring managers lose evenings mapping resumes to requirements (E-11, E-13). S-4 needs the applicant's skills as a set, without inventing any.

## 2. Scope
Turn `redacted_text` into a set of skills, matched against the posting's skills, by the rules extractor or an LLM.

## 3. Non-goals
- No scoring (AG-6), no explanation (AG-7).
- No synonym matching until Q-9 is answered.

## 4. Interface
`jobsboard.agents.skill_extraction.SkillExtractionAgent`, `name = "skill_extraction"`.
- Input: `redacted_text: str`, `posting_skills: list[PostingSkill]`, `llm_allowed: bool`.
- Output `Skills`: `skills: list[Skill{name, normalized}]`, `source: Literal["rules", "llm"]`.
- `RulesExtractor` and `LLMExtractor` share one interface; `LLMClient` adapter, mocked in CI.

## 5. Data
Upserts `application_skills` (application_id, skill, normalized, source).

## 6. Rules
- **R1.** Reads only `redacted_text`, never `extracted_text` or the file.
- **R2.** If `llm_allowed` is false, or no provider is configured, use the rules extractor (AC-27).
- **R3 (schema).** LLM output must match the `Skills` JSON schema; on a mismatch or timeout, `retry` once, then fall back to rules. Never stuck on the LLM.
- **R4 (grounding).** Every LLM skill must appear in the text (case-insensitive) or it is dropped.
- **R5.** Normalization is `strip()` + `casefold()` (A-5); no synonyms (Q-9).
- **R6 (cache).** LLM results are cached by (document hash, posting skills, prompt version) and deleted with the application.

## 7. Edge cases
- A skill split across a line break; "C" vs "C++" vs "C#".
- A posting with no skills (empty output, still `ok`).
- An LLM that returns a skill not in the text (R4).

## 8. Decisions (D) and open questions (OQ)
- D1. The Milestone 2 cut-line decision (plan §5 step 13): if the LLM extractor does not match or beat the rules on the evaluation set, ship rules only.
- OQ-1 (Q-9). Do synonyms count? Do not build anything that depends on this. Stop and ask.
- OQ-2 (Q-13). Which provider is `uk_eu_approved`? Stop and ask.

## 9. Acceptance tests
Contract tests `tests/agents/test_ag5_skill_extraction.py` (not yet written) with the LLM mocked; AC-27 in `tests/test_s16_compliance.py`. `eval/extraction_accuracy.py` reports precision and recall per extractor.
