# Agent design doc AG-7: Narrator (explanation)

**Story:** S-12 (below the cut line; it rests on A-7 only). **Owner:** Aditya (this clone; originally Ketan). **LLM:** optional, behind a template.
**Status:** built 2026-11-16 (the 7th document step; contract tests pass; migration 0015); revised 2026-11-16 (S-12 D1 to D4 decided by Aditya). Gap-checked 2026-11-16: `AG-7-gap-check-reply.md`, `AG-7-gap-adjudication.md`. Contract: `docs/design/architecture.md` §4.1.

## 1. Problem
A recruiter may want a short written reason for a fit to pass on to the hiring manager (A-7, no interview evidence). No LLM provider is approved (Q-13), so an LLM-only explanation would show nothing to anyone today.

## 2. Scope
The seventh step of the document workflow, after Gauge (AG-6): write an explanation of at most `EXPLANATION_MAX_WORDS` (60) words from the stored score's skill lists, by template, or by an LLM when the application allows it and a client is configured and the reply passes the checks.

## 3. Non-goals
- Never blocks, changes or reorders a score or a stage; never reads `extracted_text`, `redacted_text` or the file.
- No explanation of anything but skills (no experience, level or soft skills, E-14).
- No real LLM provider (Q-13).

## 4. Interface
**Built on:** the agent contract (`jobsboard.agents.base`: synchronous `run(input, ctx) -> AgentResult[Out]`, statuses `ok`, `retry`, `reject`, `needs_review`, the output in `AgentResult.output`; Pydantic models; the agent opens its own `transaction()`; an exception is a failed attempt, Conductor R2: 3 attempts, waits of 10 s and 60 s, then the run fails and the score stays without an explanation); the Conductor's input builders `(subject_id, outputs)` in `orchestrator/document_workflow.py`, whose step list gains `explanation` after `scoring` (this task); Gauge's `ScoreResult` output; `applications.llm_allowed` (Warden, AG-4 R8; null counts as false); `AgentContext.llm` (`complete(system, prompt) -> LLMReply` with `.text`; raises `LLMUnavailable`; no timeout setting in the adapter; `None` in the worker until Q-13, so "configured" means `ctx.llm is not None`; `ScriptedLLM` already exists for tests); S-4's whole-word skill test `jobsboard.scoring.find_skills`; one `scores` row per application, keyed by `application_id`.

`jobsboard.agents.explanation.ExplanationAgent`, `name = "explanation"`.
- Input `ExplanationInput`: `application_id`, `document_id` (the run's subject, for logs), `scored: bool`, `matched_required`, `missing_required`, `matched_preferred`, `missing_preferred` (the posting's spellings and case, in the posting's order), built from the `scoring` step's output and the subject id.
- Output `Explanation`: `application_id`, `text: str | None`, `source: Literal["template", "llm"] | None`.
- `jobsboard.explanation.template(matched_required, missing_required, matched_preferred, missing_preferred, *, max_words) -> str` (pure; R2). `max_words` must be at least 1 (`ValueError` otherwise).
- `jobsboard.explanation.SYSTEM_PROMPT` and `PROMPT_TEMPLATE` (module constants): the four lists as JSON arrays and the limit; plain, neutral English; no headings or lists. Tests check the prompt's content, not its wording.
- Setting `EXPLANATION_MAX_WORDS = 60` in `settings.py` (a constant, like the other S-12 decisions).

## 5. Data
Migration `0015` (Alembic): `scores.explanation` (text, null) and `scores.explanation_source` (text, null; CHECK in `template`, `llm`; CHECK both null or both set). Gauge's `save_score` sets both to null when it writes a score (this task), so a stale explanation never sits next to a new score; Narrator then writes them. Applications scored before this build stay null until re-scored (a new resume); there is no backfill.

## 6. Rules
Order in `run`: R4, then R5, then R3 or the template, then the write.
- **R1 (input).** The four skill lists only: no resume text, no name, no other personal data reaches the template or the LLM.
- **R2 (template).** `n` = matched plus missing required; `q` = matched plus missing preferred. Sentences, joined by one space:
  - Required, when `n > 0`: `Matches {m} of {n} required skills: {matched}; missing {missing}.` (the `: {matched}` part only when `m > 0`, the `; missing {missing}` part only when something is missing). When `n = 0`: `No required skills.`
  - Preferred, only when `q > 0`: `Matches {p} of {q} preferred skills: {matched}; missing {missing}.` (same parts rule).
  - "skills" stays plural for every count. Skills are joined with `, ` in the posting's order, spelled and cased as the posting has them (S-6 already refuses empty skills, repeats, and skills in both lists; commas or semicolons inside a skill are kept as they are). Words are counted by splitting on whitespace ("machine learning" is two words, "C++" one).
  - Shortening, while the text is over `max_words`: among the four lists showing more than one skill, take the one showing the most (ties: matched required, missing required, matched preferred, missing preferred), and show one skill fewer, written `a, b and {k} more` (no comma before "and"; `and 1 more` is allowed). Each pass shows one skill fewer, so it ends. If every list shows one skill and it is still over, drop the preferred sentence; if still over, keep the first `max_words` words.
- **R3 (LLM, optional).** Used only when `llm_allowed` is true **and** `ctx.llm` is not `None`. One call, no retry. The reply is stripped; it is used only if it is not empty, has at most `max_words` words, and names required skills as follows, using S-4's whole-word test (`find_skills`, case-insensitive; "Java" is not found in "JavaScript"): every required skill when `n <= 4`; otherwise at least one matched required skill if any is matched and at least one missing required skill if any is missing. With `n = 0` this check passes. Preferred skills are not checked. Otherwise, or on `LLMUnavailable` or any exception from `complete`, the template is used. Never `retry` or `reject` because of the LLM.
- **R4 (not scored).** When `scored` is false, nothing is called or written; `ok` with `text = None`, `source = None`.
- **R5 (current, idempotent).** In one transaction: lock the `scores` row (`FOR UPDATE`); if there is none, or its four lists differ from the input's (re-scored meanwhile), write nothing and return `ok` with `text = None`; if it already has an explanation, return it unchanged without calling the LLM. Otherwise write the text and source. The template gives the same text for the same lists.
- **R6 (privacy).** Logger `jobsboard.agents.explanation`, INFO: the application id, the source, the word count, and for a refused LLM reply the reason only (`too_long`, `missing_skill`, `empty`, `unavailable`); never the text, the prompt or the reply. Not scored: one line with the application id. Database errors are not caught.

## 7. Edge cases
- Nothing missing; nothing matched; no required or no preferred skills; a posting with no skills (`No required skills.` only).
- A long skill list shortened by R2; an LLM reply that is too long or leaves out required skills (R3: template).
- LLM unavailable (template).

## 8. Decisions (D) and open questions (OQ)
- D1 to D4: see S-12 §8 (decided by Aditya Pothuri 2026-11-16).
- OQ-1 (A-7). Do recruiters read and trust it? Not settled; S-12 stays below the line and is reported as an assumption.
- OQ-2 (Q-13). Which LLM provider is approved. Stop and ask.

## 9. Acceptance tests
AC-18 in `tests/test_s12_explanation.py`. Contract tests `tests/agents/test_ag7_explanation.py` (the template, R2's shortening, R3 with `ScriptedLLM`, R4, re-scoring). Both written in the design step and skipped until the build; the skips are removed with Aditya's approval (AGENTS.md). The build is one task with S-12, started only when Aditya approves its plan; it ends when AC-18 and the contract tests pass. Build files: migration `0015`, `explanation.py`, `agents/explanation.py`, `orchestrator/document_workflow.py`, `db/scores.py` (`save_score`, `score_view`), `comparison.py`, `settings.py`.
