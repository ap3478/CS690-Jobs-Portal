# Agent design doc AG-7: Narrator (explanation, stretch)

**Story:** S-12 (below the cut line). **Owner:** Ketan. **LLM:** yes.
**Status:** designed only; built only if everything above the line is green.

## 1. Problem
A recruiter may want a short written reason for a fit to pass on (A-7, no interview evidence).

## 2. Scope
Write at most `EXPLANATION_MAX_WORDS` words naming matched and missing required skills.

## 3. Non-goals
- Never blocks or changes a score; never reads `extracted_text` or the file.

## 4. Interface
`jobsboard.agents.explanation.ExplanationAgent`, `name = "explanation"`. Input: `Score`. Output `Explanation{text: str}`.

## 5. Data
Writes `scores.explanation`.

## 6. Rules
- **R1.** Input is the score lists only (no resume text), so no personal data reaches the LLM.
- **R2.** Output naming a skill not in the lists, or over the word limit, is dropped; the step still returns `ok`.
- **R3.** Never returns `retry` more than once and never `reject`.

## 7. Edge cases
- No missing skills; LLM unavailable (no explanation shown).

## 8. Decisions (D) and open questions (OQ)
- OQ-1 (A-7). Do recruiters read and trust it? Not settled; it stays below the line.

## 9. Acceptance tests
AC-18 in `tests/test_s12_explanation.py` (not yet written), LLM mocked.
