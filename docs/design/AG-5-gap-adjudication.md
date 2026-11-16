# Gap check adjudication: AG-5 (Scout)

Each question from `AG-5-gap-check-reply.md` is marked **Real gap** (then decided in `AG-5.md`) or **Answered**. Section references are to the revised `AG-5.md`. Adjudicated by Claude Code (Claude Opus 5.5) on 2026-11-16, for review by Aditya Pothuri. Every decision follows from code already built or an existing rule; none needed a new decision from Aditya, and no open question (Q-9, Q-13) was settled.

| # | Verdict | Resolution in AG-5.md |
| --- | --- | --- |
| 1 | Real gap | §4 Built on: `get_posting` and `documents_of`, in the agent's own `transaction()`; no DB handle on the context. |
| 2 | Real gap | §4: two lists, posting order; S-6 validation rules out empty entries. |
| 3 | Real gap | §4: S-6 forbids a skill in both lists and repeats within a list. |
| 4 | Real gap | §4: not stored; Gauge reads the posting. |
| 5 | Real gap | §4: every document is a resume upload (S-8 D2). |
| 6 | Real gap | §4: no soft delete. |
| 7 | Real gap | R6: ordered by (`uploaded_at`, `id`), as S-8's list. |
| 8 | Real gap | R6 and §4: a held document is clean and counts; Scout runs for it only after approval. |
| 9 | Real gap | R6: never current; cannot reach Scout through the Conductor. |
| 10 | Real gap | R9: `retry` "subject missing" (the Conductor cancels); a closed posting is still extracted. |
| 11 | Real gap | R9: database errors are not caught; an exception is a failed attempt (Conductor R2). |
| 12 | Real gap | §6 order: R6 first, so a no-longer-current document returns `current = false`. |
| 13 | Real gap | R7: posting order; stored `source` and `prompt_version`. |
| 14 | Real gap | Output: `source` is the extractor used (`rules` with none found); R8: `rules`; `None` only when not current. |
| 15 | Real gap | R3: `rules`, `prompt_version` null, log `llm_fallback`. |
| 16 | Real gap | §5 and R7: `skill_extractions` records "found none"; a current resume with none found clears older rows (D4). |
| 17 | Real gap | R7 uses `skill_extractions`, so a zero-skill result is not re-extracted. |
| 18 | Real gap | §4: the output carries `prompt_version` too. |
| 19 | Real gap | §4 Built on: Pydantic, `model_dump(mode="json")`. |
| 20 | Real gap | §4 Built on: `complete(system, prompt) -> LLMReply`; `LLMUnavailable`. No temperature setting in the adapter. |
| 21 | Real gap | §4: module constants; tests check content, not wording. |
| 22 | Real gap | R2: LLM result on its own. |
| 23 | Real gap | R3: parsing rules listed (fence stripped, extra keys ignored, `[]` valid, `null` or array a failure, repeats dropped). |
| 24 | Real gap | R3: any exception from `complete` is a failure. |
| 25 | Real gap | R3: at once, same prompt. |
| 26 | Real gap | R4(b): `find_skills(text, [skill])`; it uses `casefold()` and returns stripped spellings. |
| 27 | Real gap | §5: Alembic `0011`; PostgreSQL. |
| 28 | Real gap | §5: indexed. |
| 29 | Real gap | §5: one `datetime.now(UTC)` per write. |
| 30 | Real gap | §4 Built on: the agent's own transaction. |
| 31 | Real gap | R6: checked again after `SELECT … FOR UPDATE` on the application row. |
| 32 | Real gap | R9: logger, level, fields. |
| 33 | Real gap | §9: AC-27's assertions stated. |
