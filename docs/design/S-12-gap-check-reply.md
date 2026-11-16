# Gap check reply: S-12 (a short written explanation of fit)

Reply of a fresh Claude Code subagent (Claude Opus 5.5), 2026-11-16, given only `prompts/gap_check_prompt.md` and the full text of `S-12.md` as it stood before this check, and told not to read any other file. Recorded verbatim. Verdicts are in `S-12-gap-adjudication.md`.

---

I didn't read or change any files, as you asked. Each item below is something I would have to guess at to build S-12 from this doc alone.

**Things the doc points to but doesn't include**
1. What is the exact wording of AG-7's template, including sentence structure, punctuation, list style and any "and N more" phrasing?
2. What checks does AG-7 R3 run on an LLM reply?
3. What do `scores.explanation` and `scores.explanation_source` look like in AG-7 §5? I need the column types, whether they can be null, and the allowed values of `explanation_source` (for example "template" or "llm").
4. Where exactly does Narrator sit in the step list, what is the step called, and what does it read from Gauge's output?

**Word limit (D2 = 60)**
5. How are words counted? Splitting on whitespace, or something else? Does "scikit-learn", "C++" or "machine learning" count as one word or several?
6. If a long skill list would push the template over 60 words, how are skills chosen or dropped, and in what order (posting order, weight, alphabetical)?
7. Is 60 enforced by truncating the text, by building the template to fit, or only by rejecting LLM output that runs over?
8. Can one skill name exceed the limit on its own, and what happens then?

**Which skills appear, and how they are named**
9. Section 2 says "matched and missing skills" but R1 only covers required skills. Do preferred or optional skills appear at all?
10. Are skills shown with the posting's wording, the resume's wording, or a canonical name? What casing?
11. R1 only covers applications with at least one matched and at least one missing required skill. What should the text say when every skill matches, none match, or the posting has no required skills? Is the explanation still non-null in those cases?
12. How should duplicate skills, empty skill names or skills with special characters be handled?
13. When the acceptance test checks that a skill is "named", is that an exact substring match? Is it case-sensitive?

**When Narrator runs, and what happens if it fails**
14. Does Narrator run in the same request or transaction as scoring, or later? How long can "scored but Narrator has not run yet" last?
15. If Narrator fails or raises, does the field stay `null`, does the whole document workflow fail, or does it retry?
16. Should the explanation be regenerated when the score is recomputed for some reason other than a re-upload, or when the posting's required skills change?
17. If an application has more than one score row, which row does the explanation come from?

**Existing data and re-uploads**
18. Do I need a database migration to add the two columns, and how does this project do migrations?
19. For applications scored before this build, is there a backfill, or do they stay `null` until something re-scores them? What can trigger a re-score?
20. "Gauge clears the old explanation": is changing Gauge part of this task? Should the API return `null` between the clear and Narrator's new write?

**LLM path (D1, R2)**
21. Section 3 says "no LLM provider", but R2 and D1 describe an LLM rewrite. Do I build the LLM branch now (with a client interface and a fake for tests), or only the template?
22. What field or flag says an application "allows" an LLM rewrite, and what is its default?
23. What counts as a client being "configured"? An environment variable, a settings object, dependency injection?
24. If the LLM call times out, errors or fails R3, is the template stored silently? Is the failure logged?

**API and access (R3)**
25. Should `explanation_source` be returned in either response, or only stored?
26. Where does `explanation` go in each comparison candidate object? Does field order matter to the existing exact-field tests?
27. For the hiring manager's own reports in the comparison view, is the whole candidate hidden (as S-11 does now), or should anything about the explanation also be handled specifically?
28. Is any access behaviour new here, or is it all inherited from S-4 and S-11 (for example, a hiring manager calling `GET /applications/{id}` gets whatever status S-4 already returns)?

**Process and scope**
29. The status is "designed only, below the cut line". Am I cleared to build it now?
30. Exactly which existing tests will need new expected values (the S-11 comparison fields, the document step list, anything else)? Do I stop and get Aditya's approval before each one?
31. Which files am I allowed to change? No task prompt names them.
32. Is the template text fixed, so the same input always gives the same output? Any requirements on language or locale?
