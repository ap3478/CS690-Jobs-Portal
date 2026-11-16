# Agent design doc AG-5: Scout (skill extraction)

**Story:** S-4. **Owner:** Aditya (this clone; originally Ketan). **LLM:** optional, behind a rules extractor; off while no provider is approved (Q-13).
**Status:** built 2026-11-16; AC-27 and the contract tests pass; migration 0011. Revised 2026-11-16 to match what is built (S-4, S-8, AG-4, the Conductor). Gap-checked 2026-11-16: `AG-5-gap-check-reply.md`, `AG-5-gap-adjudication.md`. Contract: `docs/design/architecture.md` §4.1.

## 1. Problem
Hiring managers lose evenings mapping resumes to requirements (E-11, E-13). S-4 needs the applicant's skills as a set, matched against the posting's skills, without inventing any.

## 2. Scope
The fifth step of the document workflow, after Warden (AG-4): for the application's current resume, find which of the posting's required and preferred skills appear in Warden's `redacted_text`, using the rules extractor, or an LLM extractor when the application allows it and a client is configured. Store the result for Gauge (AG-6).

## 3. Non-goals
- No scoring (AG-6), no explanation (AG-7), no stage change (`architecture.md` R7).
- No synonym matching (Q-9): a skill counts only when the posting's own wording appears in the text.
- No skills outside the posting's list: Scout answers "which of these posting skills does the resume show", not "list every skill".
- No real LLM provider (Q-13), no result cache (D3), no re-extraction when a posting changes (postings cannot be edited, S-6 OQ-1; `POSTING_CHANGE_WORKFLOW` is not built).
- No evaluation script yet: `eval/extraction_accuracy.py` comes with the Milestone 2 cut-line decision (D1).

## 4. Interface
**Built on:**
- **The agent contract** (`jobsboard.agents.base`; AG-1 §4): a class with `name` and a synchronous `run(input, ctx: AgentContext) -> AgentResult[Out]`; statuses `ok`, `retry`, `reject`, `needs_review`; input and output are Pydantic models, and the Conductor stores the output with `model_dump(mode="json")`. An exception raised by `run` counts as a failed attempt (Conductor R2: 3 attempts, then the run fails).
- **Transactions:** an agent opens its own `jobsboard.db.engine.transaction()` for its reads and writes, as Scribe and Warden do; the Conductor records the step in a separate transaction afterwards.
- **The Conductor's input builders** (`architecture.md` D4), in `jobsboard.orchestrator.document_workflow`, which also lists the steps. Scout runs only after `compliance` returned `ok`, or `needs_review` that a recruiter approved (Conductor R1, R4); a refused or rejected compliance step ends the run, so Scout never sees that document.
- **`AgentContext.llm`:** `jobsboard.adapters.llm.LLMClient` (`model: str`; `complete(system: str, prompt: str) -> LLMReply(text, model)`; raises `LLMUnavailable` for timeout, outage or rate limit). `None` in the worker until Q-13; `ScriptedLLM` in tests (records `requests`).
- **S-4's `jobsboard.scoring.find_skills(text, posting_skills) -> frozenset[str]`:** posting spellings (stripped) found as whole words after `casefold()`, whitespace between a skill's words matching any whitespace. A word boundary is any character that is not a letter, digit or `_`, so "Java" is not found in "JavaScript", but "C" is found in "C++" and "C#" (S-4 R6 accepts this).
- **The posting's skills:** `jobsboard.db.postings.get_posting(s, posting_id)` returns `required_skills` and `preferred_skills`, each a list in the posting's order. S-6 validation guarantees every entry is non-empty after `strip()`, no repeats within a list, and no skill in both lists (`skill_key` = `strip().casefold()`).
- **The documents:** `jobsboard.db.documents.documents_of(s, application_id)`. Every document of an application is a resume upload (S-8 D2; there is no other kind and no soft delete).
- **AG-4's `ComplianceResult`:** `document_id`, `application_id`, `redacted_text`, `llm_allowed`.

`jobsboard.agents.skill_extraction.SkillExtractionAgent`, `name = "skill_extraction"`.
- Input `SkillInput` (Pydantic): `document_id`, `application_id`, `redacted_text: str`, `llm_allowed: bool`, built from the `compliance` step's output.
- Output `Skills` (Pydantic): `document_id`, `application_id`, `current: bool`, `skills: list[Skill]`, `source: Literal["rules", "llm"] | None`, `prompt_version: str | None`. `Skill{name, normalized}`: `name` is the posting's stripped spelling, `normalized` is `name.strip().casefold()` (A-5). `skills` is in the posting's order, required first, then preferred. Whether a skill is required or preferred is not stored: Gauge reads the posting.
- `RulesExtractor` and `LLMExtractor` (same module) share `extract(text: str, posting_skills: Sequence[str]) -> list[str]` (posting spellings found, in posting order). `RulesExtractor` calls `find_skills`. `LLMExtractor(client)` builds the prompt of R3, checks the reply, and raises `LLMExtractionFailed` after two failures.
- `PROMPT_VERSION = "ag5-v1"`; `SYSTEM_PROMPT` and the prompt template are module constants. Tests check the prompt's content (the posting skills and the redacted text are in it, and nothing else from the application), not its exact wording.

## 5. Data
Migration `0011` (Alembic; tests run on PostgreSQL): table `application_skills`: `application_id` (foreign key to `applications`, `ON DELETE CASCADE`), `document_id` (foreign key to `documents`, `ON DELETE CASCADE`, indexed), `skill` (the posting's spelling), `normalized`, `source` (CHECK `rules` or `llm`), `prompt_version` (null for rules), `extracted_at` (timestamptz, one `datetime.now(UTC)` for all rows of one write); primary key (`application_id`, `normalized`).

Table `skill_extractions` (one row per application): `application_id` primary key and foreign key `ON DELETE CASCADE`, `document_id` (foreign key `ON DELETE CASCADE`), `source`, `prompt_version`, `skill_count`, `extracted_at`. It records which document the application's skills came from, including when none were found, so a re-run (R7) and Gauge can tell "extracted, found none" from "never extracted". No resume text is stored in either table.

## 6. Rules
Order in `run`: R9-input checks, R6 (current), R7 (already done), R2 to R4 (extract), R6 again under the lock, write.
- **R1 (input).** Reads only `redacted_text` from its input; never `extracted_text`, the stored file, or the original upload (`architecture.md` R8).
- **R2 (which extractor; AC-27).** Use `LLMExtractor` only when `llm_allowed` is true **and** `ctx.llm` is not `None`; otherwise `RulesExtractor`, and the LLM client is never called. `llm_allowed` was set by Warden (AG-4 R8) and is false for everyone while no provider is approved. The LLM result is used on its own, not merged with the rules result.
- **R3 (LLM reply).** The prompt gives the posting's skills as a JSON list and the redacted text, and asks for JSON `{"skills": [<posting skills found>]}`. Parsing: the reply is stripped; one surrounding Markdown code fence (```` ``` ```` or ```` ```json ````) is removed; it must then be a JSON object whose `skills` is a list of strings (extra keys ignored; `[]` is a valid answer; repeats are dropped). Anything else (not JSON, a top-level array, `skills` missing or `null`, a non-string entry) is a failure, as is `LLMUnavailable` or any other exception from `complete`. Scout calls the LLM at most twice per run, the second time at once with the same prompt; after two failures it uses `RulesExtractor` for this run (`source = "rules"`, `prompt_version = None`) and logs `llm_fallback`. It never returns `retry` because of the LLM, so a run is never stuck on it.
- **R4 (grounding).** An LLM skill is kept only if (a) its `strip().casefold()` equals a posting skill's normalized form (the posting's spelling is stored), and (b) `find_skills(redacted_text, [that posting skill])` finds it (same whole-word test, `casefold()` on both sides). Anything else is dropped. With Q-9 open, the LLM can therefore only confirm or drop what the rules would find (D2).
- **R5 (normalization).** `strip()` + `casefold()` (A-5), as S-4 and S-6 use; no synonyms (Q-9).
- **R6 (current resume; S-8 D2).** `current` is true when this document is the application's latest, by (`uploaded_at`, `id`) as S-8's document list orders them, among documents with `scan_status = "clean"`. A document still paused at Warden's review counts: it is clean, and its skills arrive when the review is approved. When it is false, Scout writes nothing and returns `ok` with `current = false`, `skills = []`, `source = None`. The check is made again inside the write transaction after locking the application row (`SELECT … FOR UPDATE`), so an older resume's late run never overwrites a newer one's result. A document that is not clean or not of `application_id` is never current (and cannot reach Scout through the Conductor).
- **R7 (idempotent).** If `skill_extractions` names this document for the application, return its stored rows in posting order, with the stored `source` and `prompt_version`, and call no extractor. Otherwise extract, then replace the application's `application_skills` rows and its `skill_extractions` row in one transaction (a current resume with no skills found clears the older resume's rows).
- **R8 (no posting skills).** A posting with no skills: no extractor is called; `skills = []`, `source = "rules"`, and the `skill_extractions` row is written with `skill_count = 0`.
- **R9 (missing data, privacy).** The application, the document or the posting missing (erased meanwhile): return `retry` with reason `subject missing`; the Conductor cancels the run on its next attempt (R6). A closed posting is still extracted. Database errors are not caught: the Conductor counts the exception as a failed attempt. Logs (logger `jobsboard.agents.skill_extraction`, INFO) give the document id, `current`, the source and the number of skills found; never the text, the prompt or the reply.

## 7. Edge cases
- A skill split across a line break ("Spring\nBoot"): `find_skills` matches any whitespace between words.
- "Java" vs "JavaScript": not found (S-4 R6). "C" in "C++" or "C#": found by the rules, a known false positive of S-4 R6; the LLM path is the only way it can be dropped (D2).
- A skill hidden by Warden's redaction (a line that also held a health word): not found. A recruiter sees the full original on review (AG-4 R9).
- An LLM that returns a skill not in the text, not on the posting, or a different case of a posting skill: R4 (a different case of a posting skill is kept, stored in the posting's spelling).
- An application with two clean resumes whose runs finish out of order: R6 keeps the latest's skills.

## 8. Decisions (D) and open questions (OQ)
- D1. The Milestone 2 cut-line decision (plan §5 step 13): if the LLM extractor does not match or beat the rules on the evaluation set, ship rules only.
- D2. Under R4 and Q-9 the LLM's only possible gain is dropping false positives of the rules. It is built and tested with `ScriptedLLM` only, so the path is ready when Q-13 and Q-9 are answered.
- D3. No LLM result cache: R7's stored result already makes a re-run free; a cache waits for a real provider.
- D4 (2026-11-16). `skill_extractions` added so "found none" is recorded (gap check 16, 17); Gauge reads its input from Scout's output, not from these tables.
- OQ-1 (Q-9). Do synonyms count? Do not build anything that depends on this. Stop and ask.
- OQ-2 (Q-13). Which provider is `uk_eu_approved`? Stop and ask.

## 9. Acceptance tests
- AC-27 (`tests/test_s16_compliance.py::test_ac27_uk_no_approved_llm_uses_rules`): a UK application to a London posting, a `ScriptedLLM` with no replies in the context; after the compliance review is approved and the run continues, `llm.requests == []` and every `application_skills` row has `source = "rules"`. Skipped until Scout is built.
- Contract tests `tests/agents/test_ag5_skill_extraction.py`, written in the design step and skipped until the build (a team member removes the skips with Aditya's approval, AGENTS.md), with the LLM mocked by `ScriptedLLM`: R2 to R9 and §7.
- Build files: `agents/skill_extraction.py`, `db/skills.py` (tables and queries), migration `0011`, `orchestrator/document_workflow.py` (step and input builder). Build order: Scout (AG-5), then Gauge (AG-6).
