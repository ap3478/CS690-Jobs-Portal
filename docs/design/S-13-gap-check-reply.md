# Gap check reply: S-13 (a rejection notice with the stage reached and whom to ask)

Reply of a fresh Claude Code subagent (Claude Opus 5.5), 2026-11-16, given only `prompts/gap_check_prompt.md` and the full text of `S-13.md` as it stood before this check, and told not to read any other file. Recorded verbatim. Verdicts are in `S-13-gap-adjudication.md`.

---

These are the questions I would have to guess at to build S-13 from this design doc alone. I have not answered them.

**Contact (`feedback_contact`)**
1. Where do `display_name` and the work email come from? Which table and columns hold them for the user in `postings.created_by`? Is "work email" a different field from some other email on the user record?
2. What does `created_by` hold: a user id, a username or an email? How is it joined to a name and an email?
3. What should be shown if the recruiter has no display name or no email, or their account has been deactivated or deleted, or they have left the company?
4. Should the contact be the posting's current recruiter if the posting has been reassigned, or always the original `created_by`?
5. What should happen if the posting is closed or deleted? Is the contact still shown?
6. What should happen if `created_by` is the applicant themself?
7. Are the JSON keys exactly `display_name` and `email`, nested under `feedback_contact`?

**Stages and labels**
8. What exactly are the "four non-rejected stages", as S-1 names them in its enum?
9. What does `APPLICANT_STAGE_LABELS` give for each of them? The doc only shows Interview → "Interviewing" and Applied → "Received". Is the mapping already defined by S-2, or do I define it here?
10. Is `stage_before_rejection` stored as the internal stage name (for example "Interview") or as the applicant-facing label?
11. Should the database enforce the allowed values, for example with a CHECK constraint or an enum type?
12. A move from Offer to Rejected:
    - Is it allowed?
    - If so, what is `last_stage_reached`?
    - Does OQ-1 (declined or rescinded offers, not built) mean I should block it, store it, or ignore it?
13. Is a move from Rejected to Rejected refused, or a no-op? If it gets through, it must not overwrite `stage_before_rejection` with "Rejected". Should I guard against that?
14. Is there a Withdrawn stage or status? If so, do these fields apply to it?

**Data and migration**
15. Which migration tool does the project use (Alembic, hand-written SQL, or create-on-startup)? Where do migrations live?
16. Should applications rejected before this build be backfilled from stage history, if any history exists? Or must they stay null, as section 5 suggests?
17. Is there another store, such as an in-memory or fake store used in tests, that also needs the `stage_before_rejection` logic, or only `SqlApplicationStore`?
18. Does `move_stage` already save inside one transaction that I can extend? Or do I create that transaction boundary here?

**Notice (AG-8 `stage_changed`)**
19. What is the exact payload shape?
    - Is the contact nested, like `feedback_contact` in the list, or flat fields?
    - What are the key names?
    - Does the notice carry an id or link back to the application?
20. Is there a human-readable message string? If so, what is its exact wording for a rejection?
21. For notices that are not rejections, should these fields be present as null or left out?
22. Does the AG-8 outbox or notices table already exist, or is it created in this same build? Which module owns it?
23. Is the applicant the only recipient? Does the recruiter, or the manager under S-5, also get a notice?
24. If the recruiter is the applicant's manager, does S-5's manager notice still fire, so they get a duplicate, or is it suppressed?
25. Should pre-build rejections get a notice now, retroactively, or never?

**API surface**
26. Should the response from `POST /applications/{id}/stage` include `last_stage_reached` and `feedback_contact`, or only `GET /me/applications`?
27. Should recruiter-facing endpoints expose `stage_before_rejection`?
28. Is `GET /me/applications` already limited to the caller's own applications, which would mean R4 needs nothing new? Or must I add a check?
29. What status code and error body should be returned when another user tries to see someone's entry?
30. Does S-2's `status` value "Not progressing" already exist, or is it built in this same task?

**Scope and tests**
31. AC-19 is the only test. The edge cases have no tests: rejected straight from Applied, rejected before this build, and recruiter is the applicant's manager. `tests/` is off-limits, so is it acceptable to cover them with no test? Or should I ask the team to write those tests?
32. One task covers S-2, S-13 and AG-8 `stage_changed`. Which test or tests count as the "check named in the task prompt" that ends the task? Which files may I change?
