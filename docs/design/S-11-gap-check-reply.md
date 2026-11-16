# Gap check reply: S-11 (compare shortlisted candidates)

Reply of a fresh Claude Code subagent (Claude Opus 5.5), 2026-11-16, given only `prompts/gap_check_prompt.md` and the full text of `S-11.md` as it stood before this check, and told not to read any other file. Recorded verbatim. Verdicts are in `S-11-gap-adjudication.md`.

---

These are the questions I would have to guess the answer to if I built S-11 from this design doc alone. I have not answered any of them, and I read no files.

**A. Scope of the task and process**
1. Which files may I change? AGENTS.md says to change only the files the task prompt names, and no task prompt has named any.
2. What check ends the task? AC-17 stays skipped until a team member removes the skip, so I can't tell what "passes" means for the build.
3. Is the build one task (AC-17) or the whole story? AGENTS.md allows one acceptance criterion per task. §9 says "the build adds rule tests for R1 to R5, the assignment endpoint and §7".
4. Who writes those new rule tests, and in which file? `tests/` is off-limits to me under AGENTS.md.
5. Can I assume the `hiring_manager` role already exists in the roles enum and in `require_role`, or do I add it?
6. Can one account hold more than one role (for example recruiter and hiring_manager)? If so, which rules apply: R2 hiding, `hidden_count` = 0, the 404 masking?

**B. Assignment endpoint (S-6 change)**
7. What do the 422 body's remaining fields (the "...") contain? Which message or code text?
8. Is email matching case-sensitive? Is surrounding whitespace trimmed?
9. Does an email with no account get the same 422 as an account with the wrong role?
10. In PUT, is a missing `hiring_manager_email` key a 422, or the same as null (clear)?
11. What does PUT return for a posting that doesn't exist: 404 `posting_not_found` or something else?
12. What does a hiring manager or an applicant get when calling PUT: 403 `forbidden`, or 404?
13. In `POST /postings`, is an explicit `"hiring_manager_email": null` accepted? If the email is invalid, is the whole create rejected?
14. Does the `POST /postings` response include `hiring_manager`?
15. Does the postings list endpoint include `hiring_manager` for recruiters, or only the single-posting detail?
16. What do non-recruiters see in posting detail: the key left out, or `hiring_manager: null`?
17. If an assigned manager's role changed away from `hiring_manager` (the assignment stays), what happens when someone PUTs that same email again: 422, or no change?
18. Does the assignment still show in posting detail after that role change?
19. What happens to `postings.hiring_manager_id` if the manager's user row is deleted or erased (S-9)? What is the foreign key's on-delete behaviour (SET NULL, RESTRICT)?
20. How are migrations done in this codebase: a migration tool, or schema created in code?

**C. Access to the comparison view**
21. In what order are the checks applied? For example, does an applicant asking for a posting that doesn't exist get 403 or 404? Does a signed-out user always get 401 first?
22. Is the 404 for a manager who isn't assigned exactly the same as a real not-found, byte for byte (same body and message)?
23. Is the view available for closed postings, and for draft or archived ones if those states exist?
24. When the assigned manager's role changes to recruiter, do they now see every posting and get `hidden_count` 0 even on postings where their reports are candidates?
25. What do hiring managers get on other endpoints (posting detail, the ranked list, the pipeline): 403 or 404? Do any existing endpoints need changing to keep the non-goal "no access to anything else"?

**D. Which candidates appear (R1, R2)**
26. Which S-1 stage names count? Are Interview and Offer the exact enum values? Are stages after Offer (Hired, Accepted) excluded even though the candidate passed through the shortlist?
27. How do I detect "being erased" (S-9 D6)? Is there an existing flag or helper to reuse?
28. Is `manager_id` read at request time (current line manager), even if it changed since the person applied?
29. If the assigned hiring manager has applied to their own posting, do they see their own application?
30. Does `hidden_count` include hidden reports who are unscored? Does it leave out hidden reports who are being erased?
31. For a recruiter who is also the applicant's line manager, is the candidate always shown?

**E. Fields and values (R3)**
32. Should `title`, `required_skills` and `preferred_skills` come from the posting as it is now, or as it was when each score was stored?
33. If the posting's skills were edited after scoring, how should the four lists behave? Reorder them to the current posting order, drop skills no longer listed, or show them exactly as stored?
34. What is `flag`? What values can it take, and how does it differ from `meets_minimum`? Is it S-4's stored field verbatim?
35. What type is `fit_score` (int or float), and is it rounded?
36. In what format is `stage` serialized (`"interview"` or `"Interview"`)?
37. What counts as "unscored" (S-4 D4)? No `scores` row at all, or a row with a pending or held status? Does held-for-review get any special marker?
38. What if a candidate's `display_name` is null or empty?

**F. Ordering (R5)**
39. Should I call `rank_applicants` on the shortlisted, visible subset only, or on all applications and then filter?
40. Is `rank_applicants` usable directly, given that it may filter or format differently?
41. When candidates tie on minimum, score and applied time, is the final tie-breaker `application_id`?
42. How are unscored candidates with the same applied time ordered?

**G. Other**
43. Should views of the comparison be logged or audited?
44. Must the endpoint have no writes at all, including no "last viewed" style tracking (R4)?
