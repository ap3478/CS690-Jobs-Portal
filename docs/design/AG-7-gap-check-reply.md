# Gap check reply: AG-7 (Narrator)

Reply of a fresh Claude Code subagent (Claude Opus 5.5), 2026-11-16, given only `prompts/gap_check_prompt.md` and the full text of `AG-7.md` as it stood before this check, and told not to read any other file. Recorded verbatim. Verdicts are in `AG-7-gap-adjudication.md`.

---

These are the questions I would have to guess the answer to if I built AG-7 from this doc alone. I have not answered them.

**A. Contract and wiring**
1. What does `AgentResult` look like: its fields, its status values (`ok` / `retry` / `reject`), and where the `Explanation` goes in it? The doc only points to architecture.md §4.1.
2. Where does `document_id` in `ExplanationInput` come from? Gauge's `ScoreResult` has no `document_id`. What is the field used for?
3. Does a Conductor input builder for `explanation` already exist, or do I write one? Is registering the step as the seventh step in scope for this task?
4. §2 says the explanation is built "from the stored score's skill lists", but §4 says it comes from the `scoring` step's output. Which one is the source? If the stored score has changed since the input was built (a re-score), should Narrator check the lists match, or skip, before writing?
5. How does the agent get `applications.llm_allowed`? It is not in `ExplanationInput`. Do I read it from the database inside the agent's own `transaction()`? What if the value is null or the row is missing: is that treated as false?
6. Which `scores` row does Narrator write to? Is it keyed by `application_id`? What if an application has several score rows, or none even though `scored` is true?
7. If the database write fails, should the agent return `retry`, `reject`, or raise? R3 only rules out `retry` and `reject` because of the LLM.

**B. Data and migration**
8. What migration mechanism, file name and number should I use? Should `explanation_source` get a CHECK constraint, and should the two columns be forced to be both null or both set?
9. Is changing Gauge's `save_score` to null both columns part of this task? Which files am I allowed to touch?

**C. Template (R2)**
10. Is `{n}` equal to matched plus missing? Does "the posting has any required skills" mean that sum is above zero?
11. How are the sentences joined: one space, or something else?
12. Should "skills" become "skill" when the count is 1 (for example "1 of 1 required skills")?
13. What is the exact format when a list is shortened: `a, b and 3 more` or `a, b, and 3 more`?
14. Is "longest list" measured by number of skills or by number of words? If two lists tie, which is shortened first?
15. When a list has already been shortened, does its `and {k} more` count toward its length when picking the next list to shorten?
16. Dropping one skill and adding `and 1 more` can make the text longer (+3 words, minus the skill's words). Does the loop allow `and 1 more`, or should it drop at least 2 at once? What guarantees the loop ends?
17. If every list is down to its first skill and the text is still over the limit (long skill names, or a small `max_words`), what should happen? Truncate, return it over the limit, or raise?
18. Should `max_words` be checked (zero, negative, smaller than `No required skills.`)?
19. How should skill names that contain commas or semicolons, empty strings, or duplicates be handled?
20. Are the two "missing" lists also in the posting's order, and is the case of each spelling kept?

**D. LLM (R3)**
21. What exactly are the system text and prompt text? How are the lists and the limit formatted in them, and what tone or format should they ask for?
22. What is the shape of `LLMReply` (for example `.text`)? Should the reply be stripped or normalised before checking and storing? Does an empty reply count as failing?
23. "Names a skill case-insensitively": is that a plain substring match or a whole-word match? For example, does "Java" count as named inside "JavaScript"?
24. Does "at most 4 required skills" mean matched plus missing is 4 or fewer?
25. When there are more than 4 required skills but nothing is missing (or nothing is matched), "at least one matched and one missing" cannot be met. Is the template always used then, or is the rule relaxed?
26. With zero required skills, does the check pass automatically? Should preferred skills be checked, or skills the reply names that are not in any list?
27. Is there a timeout on the LLM call?
28. R5 says re-runs are idempotent, but the LLM can give different text each time. Is that acceptable? Should a re-run skip work, or reuse an explanation that already exists?
29. Is R4 (not scored) checked before anything else, so no LLM call is made when `scored` is false?

**E. Logging (R6)**
30. What logger name, level and message format should I use? Should I log when nothing is scored, and log why the LLM reply was rejected (the reason only, not the text)?

**F. Settings, exposure and tests**
31. Where does `EXPLANATION_MAX_WORDS` live (a settings module, constants, or an environment-variable override)?
32. Is the explanation shown in any HTTP API response? Who can see it (recruiter only?), and with what JSON shape and error codes? What does AC-18 actually test?
33. Which parts of S-12 D1 to D4 affect the build, apart from D2? I cannot see S-12 §8.
34. Both test files are skipped. Who removes the skip markers? AGENTS.md forbids removing skip markers to make code pass.
35. S-12 is below the cut line and OQ-1 is open. Is the build actually approved to start now, or only the design?
36. Is Pydantic already in `requirements.txt`? Is `ScriptedLLM` an existing test fixture, or must I write it?
