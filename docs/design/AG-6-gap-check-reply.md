# Gap check reply: AG-6 (Gauge)

Reply of a fresh Claude Code subagent (Claude Opus 5.5), 2026-11-16, given only `prompts/gap_check_prompt.md` and the full text of `AG-6.md` as it stood before this check, and told not to read any other file. Recorded verbatim. Verdicts are in `AG-6-gap-adjudication.md`.

---

These are the questions I would have to guess at to build AG-6 (Gauge) from this design doc alone. I have not answered them.

**Agent contract and wiring**
1. What exactly is the agent contract? Is there a base class? What is the method name and signature (for example `run(input, session)`)? Is it sync or async? What envelope carries the `ok` / `retry` status, and what other statuses exist?
2. Who owns the database session and the commit: the agent or the Conductor? "One transaction" with what else? Does the Conductor's step bookkeeping share it?
3. Where is the D4 input builder for `ScoringInput` defined? Which file registers "scoring" as the sixth workflow step? Am I allowed to change those files (AGENTS rule 3), or does the task prompt name only `jobsboard/agents/scoring.py`?
4. What is the exact field name in the `skill_extraction` step output that becomes `current`? Is it AG-5 R6's flag, copied straight across?
5. If `skill_extraction` failed, was skipped (for example a non-US jurisdiction or an unparsable document), or returned no output, does scoring run at all? If it does, does it score with `skills=[]` (giving 0/30/70/100) or return `scored=false`?
6. How does the Conductor get from `document_id` to `application_id`? Is that the builder's job, or must the agent check that they match?

**Reading the posting**
7. Where do the posting's required and preferred skills come from (table, columns, repository function)? Is the path application → posting? What type are they stored as?
8. If the application or posting no longer exists, should the agent fail, return `ok` with `scored=false`, or raise a domain error? Which exception class should it be?
9. Should a closed or withdrawn posting, or an application that is already rejected, still be scored?
10. If the posting's skills changed after Scout ran, I assume I use the posting as it is now. Is that right?

**Skill matching**
11. Does `score()` already normalize case, whitespace and aliases between Scout's `Skill.name` and the posting's skills? Or must the agent normalize before calling it?
12. Should duplicate skill names from Scout be removed before calling `score()`? Should the list be sorted?
13. Where does "meets_minimum (A-5)" come from? I assume `score()` computes it fully and the agent passes no threshold. Is that right?

**Settings and versions**
14. Which module and names hold `W_REQ` and `W_PREF`? Are they read when the call runs or once at import? Can tests override them?
15. Should `scorer_version` in `ScoreResult` come from the `Score` object or from the `SCORER_VERSION` constant? Does `save_score` store it itself?
16. Is `fit_score` an int or a float? Do the `Score` field names map one-to-one onto the `ScoreResult` fields?

**Time and idempotency**
17. Where does `utcnow` come from? Is it an injected clock or `datetime.now(timezone.utc)`? Should it be timezone-aware or naive?
18. R3 says a re-run leaves one row with the same score. Should the timestamp update on a re-run, or should the original be kept? Does the test compare timestamps?

**Not-current case (R5)**
19. When `current` is false and a score from an earlier run already exists, should that row be left alone or deleted?
20. Could there be a race where `current` was true when Scout ran, but a newer resume arrived before scoring? Should the agent check again at scoring time, or trust the input flag?
21. When `scored=false`, which fields are null and which are empty lists? Is `meets_minimum` null or false? Is `scorer_version` null?

**Output shape**
22. Should `ScoringInput` and `ScoreResult` be dataclasses or pydantic models? How is `ScoreResult` turned into JSON for the step-output store?
23. What order should the matched and missing lists be in: the posting's order, alphabetical, or whatever `score()` returns?

**Errors and retry**
24. Which exceptions count as "database unreachable", and so map to `retry`? Is the agent or the Conductor responsible for that mapping? What should any other database error map to?

**Logging (R6)**
25. Which logger name and level should be used? Does "the score" mean `fit_score` only, or also `meets_minimum` and `scored`? May `document_id` be logged? Should the not-scored case be logged?

**Tests and acceptance**
26. In the document-workflow test, what are the six steps and in what order? Which fixture is "a US resume", and which posting is it scored against?
27. Is the agent's run finished when `tests/agents/test_ag6_scoring.py` passes? Its tests are skipped "until the build", but AGENTS forbids removing skip markers. Who removes them?
28. Does the read endpoint (S-4 §4) need any change, or does it already show whatever `save_score` wrote?
