# Gap check reply: AG-5 (Scout)

Reply of a fresh Claude Code subagent (Claude Opus 5.5), 2026-11-16, given only `prompts/gap_check_prompt.md` and the full text of `AG-5.md` as it stood before this check, and told not to read any other file. Recorded verbatim. Verdicts are in `AG-5-gap-adjudication.md`.

---

These are the questions I would have to guess the answers to when building Scout from AG-5 alone. I have not answered them.

**Reading data (posting, documents, context)**
1. How does Scout read the posting's required and preferred skills and the application's documents? Is there a repository or DB handle on `AgentContext`, a function in the posting module, or raw SQL? What are their names and signatures?
2. How are posting skills stored: one list or two, already stripped or not? Can a posting skill be empty or only whitespace after `strip()`? If so, is it skipped?
3. A skill can appear in both required and preferred lists, or appear twice with different case ("Python" / "python"). Which spelling is kept, and where does it sit in the order? Is it always the first one seen, from the required list?
4. Does `Skill` (or the stored row) need to say whether a skill was required or preferred, or does Gauge re-read the posting for that?
5. Does the `documents` table hold more than resumes (cover letters, other kinds)? Does R6's "latest" count only resumes? Which column says the kind?
6. Do soft-deleted documents exist, and do they count toward "latest"?
7. If two clean documents have the same `uploaded_at`, which one wins?
8. Does a document that Warden put on review hold (AG-4) count as a candidate for "current"? Does the Conductor still call Scout for a held document?
9. What if the input document is not `clean` itself, or does not belong to `application_id`? Is that `current = false`, `fail`, or an exception?
10. What does Scout return if the application, the document or the posting is missing, or if the posting is closed or withdrawn? Which `AgentResult` status, and with what error body?
11. For non-LLM failures (DB errors, a failed transaction), may Scout return `retry`? Or does only the LLM path carry the "never retry" rule?

**Order of rules and what the output contains**
12. Which check comes first, R6 (current) or R7 (rows already exist)? If rows from this document exist but it is no longer current, does Scout return those rows or `current = false`?
13. When R7 returns stored rows, are they put back into posting order (required, then preferred)? Is `source` taken from the stored rows?
14. What is `source` when no skills are found: `"rules"`, `"llm"`, or `None`? And for R8 (posting has no skills): `None` or `"rules"`?
15. When the LLM fails twice and Scout falls back to rules, is `source` `"rules"` and `prompt_version` null? Is the fallback recorded anywhere (a log line or a flag on the output)?
16. An extraction that finds nothing writes no rows. Does it still delete the rows from an older document ("replace the application's rows")? If so, Gauge cannot tell "never extracted" from "extracted, found none". Is that acceptable?
17. A rerun after a zero-skill result finds no rows, so R7 does not apply and extraction runs again (including LLM calls). Is that acceptable?
18. Is `PROMPT_VERSION` stored only in the table, or should the `Skills` output carry it too?
19. What is the exact output format the Conductor stores between steps: a dataclass, pydantic, or a JSON dict? How is it serialized?

**The LLM extractor**
20. What is the `LLMClient` / `ScriptedLLM` interface: method name, arguments (one prompt string, messages, a system prompt?), return type, timeout, model or temperature settings?
21. What is the exact prompt wording? Do the tests assert on the prompt text?
22. Is an LLM result used on its own, or combined with the rules result? D2 implies LLM-only (it can only confirm or drop), but the doc never says so directly.
23. Reply parsing:
    - Is JSON inside code fences or with whitespace around it accepted?
    - Are extra keys allowed?
    - Is `"skills": []` a valid success?
    - Is `"skills": null` a failure?
    - Is a top-level JSON array a failure?
    - Are duplicate entries allowed (deduplicated) or a failure?
24. Are exceptions other than `LLMUnavailable` (timeout, generic errors) counted as a failure toward the two-call limit, or allowed to propagate?
25. Is the second LLM call made right away with the same prompt, or with a backoff or delay?
26. R4(b): is there a public single-skill whole-word test, or should Scout call `find_skills(text, [skill])`? Does `find_skills` use `lower()` or `casefold()`, return stripped posting spellings, and remove duplicates? If it uses `lower()`, R4(a) (which uses `casefold()`) could give different results on some characters.

**Storage, transactions, concurrency**
27. Which migration tool and naming or numbering scheme should the new migration use? Do tests run on Postgres or SQLite, given that `timestamptz` and CHECK constraints are used?
28. Should there be an index on `document_id`, which R7 looks up by?
29. Where does `extracted_at` come from: DB `now()`, an injected clock on `ctx`, or one shared timestamp for all rows?
30. Who owns the transaction, Scout or the Conductor?
31. Two runs for the same application can overlap. Does Scout re-check `current` inside the write transaction or lock the application row? Otherwise an older resume's run that finishes late could overwrite the newer resume's rows, which is the case §7 says R6 handles.

**Logging**
32. For logging: which logger name and level? Is "the count" the number of skills found, the number of rows written, or the number of posting skills? Should the application id be logged too, or only the document id?

**Tests**
33. What exactly does AC-27 in `tests/test_s16_compliance.py` assert (for example, that the client is never called, or what `source` is)? The doc names the test but does not describe it.
