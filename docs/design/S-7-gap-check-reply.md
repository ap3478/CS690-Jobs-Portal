# Gap check reply: S-7

Reply of a fresh Claude Code subagent (Claude Opus 5.5), 2026-11-15, given only `prompts/gap_check_prompt.md` and the full text of the first draft of `S-7.md`, and told not to read any other file. Recorded verbatim. Verdicts are in `S-7-gap-adjudication.md`.

---

These are the questions in S-7 I would have to guess at. I have not answered any of them.

**Order of checks and precedence**
1. In what order do the checks run? For example, does a recruiter calling POST on an unknown posting get 403 or 404? Does a signed-out caller on an unknown posting get 401 or 404?
2. An employee re-applies to a posting that is now closed. Do they get 409 `posting_closed` or 409 `already_applied`?
3. Is a draft or unpublished posting "not found" (404) or "not open" (409 `posting_closed`)? Is it acceptable for a 409 to reveal to an employee that a draft posting exists?
4. Which states count as "open"? §6 R2 points to S-6 D4, but this doc does not list the states.

**Request body**
5. "Empty body or `{}`" is allowed. What happens with other bodies: invalid JSON, a JSON array or string, unknown fields, or `notice_acknowledged` sent before S-16 exists? Do we ignore them or return 422/400? With what error body?
6. Only `applicant_id` in the body is said to be ignored. Is a `posting_id` in the body also ignored, or is it an error if it differs from the path?
7. Is a JSON Content-Type required? What happens if it is missing?
8. The path `posting_id` may be malformed, for example not an integer when ids are integers. Is that 404 `posting_not_found` or FastAPI's default 422?

**Response formats**
9. What type and format is `application_id`: an integer, a UUID or a string?
10. What format is `applied_at`: ISO 8601? UTC? `Z` or `+00:00`? What precision?
11. What are the exact bodies for 401 and 403? Is it `{"detail": {"error": "not_signed_in"}}` with no other fields?
12. Does the 201 need a `Location` header?
13. Does `GET /me/applications` return 401 `not_signed_in` when signed out? The doc only says "any signed-in user".
14. Is `posting_title` the title now, or the title when the person applied, if a posting can be retitled?
15. Does the list include applications to postings that are now closed? What happens to an application if its posting is deleted, if postings can be deleted?
16. D5 says ties are broken "by `application_id`". Ascending or descending?
17. Is the list paginated or limited in size?

**Domain interface**
18. `AlreadyApplied(posting_id, applicant_id)` does not carry `application_id`, but the 409 body must include it. Do I add a field to the exception, or does the API look the application up?
19. Which exception means "posting not found"? Is there an existing one from S-6, and is it outside the `ApplyError` hierarchy?
20. Where does the apply logic live, and what is it called? Is it a function or service in `jobsboard.applications`, or a method on a repository?
21. "`jobsboard.pipeline` keeps its names." Which names exist today, and does `ApplicationRepository` stay in `pipeline`?
22. What clock supplies `applied_at`? Must it be injectable so tests can fix the time?

**Identity and sign-in**
23. How does a request identify the signed-in user and their role: a header, a token or a session? Does an S-6 sign-in mechanism already exist, and what is A-4?
24. Which users are seeded, with what ids and roles? D4 mentions "a seeded applicant" but does not define it.
25. What type is `users.id`, and does a `users` store or table exist yet?

**Data and storage**
26. AGENTS.md says Milestone 1 has no databases and uses the in-memory store. §5, however, describes tables, foreign keys, a unique constraint and a migration for "development and test databases". Is there a database? If there is, what migration tool is used? If there is not, what does "migration" mean here?
27. How should the in-memory store enforce the uniqueness on `(posting_id, applicant_id)` and the concurrency rule in R6? With a lock? Do the foreign keys have to be enforced in memory?
28. Does `created_at` exist on applications today? §5 assumes it does, to backfill `applied_at`.
29. When two requests race (R6), the loser's 409 must name the winner's `application_id`. Must that id be read back after the constraint fails?
30. Should the migration delete pre-S-7 rows in every environment, or only in dev and test? What happens to them in any other environment?

**Rules**
31. R3 covers "whatever the first application's stage". Will a future withdrawal (S-10) also block re-applying, or should I leave room for that?
32. R4 says a new application "appears in the posting's pipeline (S-1)". Does the pipeline view need any change, such as showing `applied_at` or the applicant?
33. Under D2, can a recruiter or hiring manager ever have rows in `GET /me/applications` (for example from seeded data), or is their list always empty for now?
34. E-17 mentions phone use. Is there any requirement from that for this API, or is it out of scope beyond the absence of HTML?

**Tests and scope**
35. D4 changes the setup of the S-1 acceptance tests. AGENTS.md forbids me from changing `tests/`. Who makes that change, and is it part of this task?
36. Who removes the skip marker from `test_s7_apply.py` once S-7 is built? AGENTS.md says not to remove skip markers to make code pass.
37. Is AC-13 the only check that has to pass for this task? The edge cases in §7 have no named tests.
38. Which files is this task allowed to change? AGENTS.md says to change only the files the task prompt names, and this doc names none.
