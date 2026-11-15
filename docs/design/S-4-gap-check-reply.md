# Gap check reply: S-4

Reply of a fresh Claude Code subagent (Claude Opus 5.5), 2026-11-15, given only `prompts/gap_check_prompt.md` and the full text of the first draft of `S-4.md`, and told not to read any other file. Recorded verbatim. Verdicts are in `S-4-gap-adjudication.md`.

---

These are the questions I would have to guess at to build S-4 as written, grouped by area. I have not answered any of them.

**Storage and persistence**
1. Section 5 asks for a "table" with a primary key, a foreign key, `ON DELETE CASCADE` and JSON arrays. Is this a real SQL table, or an in-memory store that only behaves like one? If it is in-memory, what does "ON DELETE CASCADE" mean, and is there any way to delete an application at all?
2. What is the name and signature of the function that saves a score? Which module does it go in, and is it in scope for this story or for Gauge/Conductor?
3. Do the application store and posting store already exist with the fields I need (posting_id, applicant_id, stage, required and preferred skills)? If not, who builds them?
4. What value and format should `scorer_version` take, and where is it defined?
5. What format and timezone should `scored_at` use (for example ISO 8601 UTC), and how precise should it be?
6. Section 5 stores `w_req`, `w_pref` and `scorer_version`, and D2 says a weight change should be "visible". The GET response doesn't list them. Should the API return them, or do they only live in storage?
7. If a posting's skills or the weights change after scoring, should anything re-score automatically, or does the stored score stay as it is until Gauge runs again?

**Weights and settings**
8. Does `settings.py` exist already? Can `W_REQ` and `W_PREF` be overridden (for example by environment variables)?
9. The weights "must sum to 1". Where is that checked (at import, at startup, or inside `score()`), and what error is raised? What float tolerance counts as summing to 1?
10. `score()` has no weight parameters. Should the domain module import `settings` directly, given that the module is meant to have no I/O, or should the weights be passed in?

**Arithmetic**
11. Float error in R2 could put a true .5 just below it (for example 84.999999), so the halves-up rule would give the wrong answer. Should I use `Fraction` or `Decimal`, or is plain float acceptable?

**Matching and lists (R4, R5)**
12. What if the same skill appears twice in one list after `strip()`/`casefold()` (for example "Python" and " python")? Do I remove the duplicate, which spelling and position do I keep, and does the duplicate count in the denominator?
13. What if the same skill is in both the required and the preferred lists?
14. Does "the posting's spelling" mean the raw string, or the string after `strip()`?
15. Does `InvalidSkill` apply to `found` entries that are empty after `strip()`, or only to posting skills? Should empty found entries be ignored instead?
16. Which value goes in `InvalidSkill(skill)`: the raw string or the stripped one? Should it be checked before any computation, and is it raised for the first bad skill only?
17. What type should `found` accept? Is a plain `str` allowed, given that a string is itself a `Collection[str]`?

**Finding skills in text (R6)**
18. `casefold()` can change string length (for example "ß" becomes "ss"), which shifts positions in the text. How should match positions be mapped back to the original text?
19. Does "letters or digits" mean Unicode `str.isalnum()` or ASCII only? Does underscore count as a word character?
20. If the first occurrence of a skill fails the boundary check (as inside "JavaScript"), do I keep searching later occurrences?
21. Should a multi-word skill ("machine learning") match across a line break or extra spaces?
22. Should R6 hold for skills that start or end with punctuation, so that "C++" is not found in "C+++" and ".NET" is not found in "ASP.NET"? Is "C#" in "C#," fine?
23. Does `find_skills` raise `InvalidSkill` for an empty posting skill, and does it strip posting skills before searching?
24. Is `find_skills` part of this story's deliverable, or does it belong to Scout (AG-5)? If both use it, which module owns it?

**HTTP endpoint**
25. What exactly does S-1 D5 say: how is a recruiter identified, and what are the 401/403 bodies? I can't see S-1.
26. Can any recruiter read any application, or only applications for their own postings?
27. What does an applicant get when calling this endpoint for their own application: 403, or the application without score fields?
28. What type is `application_id` (int, UUID or string)? What happens with a malformed ID: 404 or 422?
29. What is the exact JSON shape of the 404 `application_not_found` body?
30. What are the valid `stage` values, and where are they defined?
31. Before scoring, the four lists are empty even though the posting's skills are known. Is that intended, or should the missing lists show all of the posting's skills?

**Process and tests**
32. Removing the AC-9 skip marker is necessary to show S-4 is built, but the rules say never to remove a skip marker. Who removes it, and is passing AC-9 the only completion check?
33. Are there other acceptance criteria for S-4 besides AC-9, for example unit tests for R1–R6 and the edge cases in section 7?
34. Which files may I change for this task? The doc doesn't name them.
35. Who calls `score()` in this story if Gauge and the Conductor don't exist yet? Is a test-only path to store a score allowed, given D3 says there is no endpoint to set one?
