# Gap check reply: S-17

Reply of a fresh Claude Code subagent (Claude Opus 5.5), 2026-11-15, given only `prompts/gap_check_prompt.md` and the full text of the first draft of `S-17.md`, and told not to read any other file. Recorded verbatim. Verdicts are in `S-17-gap-adjudication.md`.

---

These are the questions I would have to guess at to build S-17 from this doc alone. I've left them unanswered, as asked.

**Jurisdiction rules (`of_country`, `resolve`)**
1. What counts as an "unknown code" (goes to EU) rather than "any other code" (goes to OTHER)? Do I check against the full ISO 3166-1 alpha-2 list? If so, where does that list come from, and can I add a dependency for it?
2. Does an empty or whitespace-only string count as `None`, as an unknown code, or as something else?
3. Is the common non-ISO code `"UK"` unknown (so EU), or an alias for GB (so UK)? The same question applies to `"EL"` for Greece, which the EU uses instead of ISO's `GR`.
4. What exactly does `resolve` take: raw country strings or `Jurisdiction` values? What are its type hints, and does it call `of_country` itself?
5. Is the 30-code EEA list to be hard-coded? Is it the current member list as of today, and who keeps it up to date?

**Offices**
6. Can `users.office_id` or `postings.office_id` be null? If an applicant or a posting has no office, is that country `None` (so EU), a 4xx error, or impossible?
7. Do the `offices` table, the `office_id` columns, the seed data and the `move-office` command already exist, or do I build them as part of this task?
8. Which seeded users and postings belong to which office? What are the seeded `legal_entity` values?
9. Does `move-office` move postings as well as employees? AC-29 says "moving an employee or a posting".
10. When a posting is created, how does it get its office? Is it the recruiter's office, a field in the request, or something else?

**Notice and versioning**
11. Is `PROFILE_VERSION` exactly `"2026-11-15"`, or is that only an example? Who changes it, and when?
12. How is `notice_version` worked out? Is it the same as `PROFILE_VERSION`, a hash of the text, or per jurisdiction or controller?
13. Does the notice version change when the posting's office changes?
14. The edge case says the notice can change between showing it and applying. What actually makes that happen, and how would a test trigger it?
15. What is the exact wording of the notice text? Is it one template or one per jurisdiction? Is it plain text or structured, and in which language?
16. The notice must state how long data is kept, the transfer basis and the contact details, but OQ-1, OQ-2 and OQ-3 are all open. Can I ship anything before they are answered (placeholders, or omitting those parts), or is the whole notice blocked?
17. What is the wording of the legitimate interest itself?
18. The notice lists the LLM provider as a recipient "only if one is allowed". Where do I read whether one is allowed? That permission is Warden's (AG-4) and out of scope here.
19. What should the transfers section say for an OTHER (US-to-US) application, and while `transfer_basis` is still null?
20. Is the controller only the posting office's legal entity, even when the applicant's office is a different legal entity? Is there a joint-controller case?
21. What types does `notice_for(posting, applicant)` take: model objects or ids? May it do I/O to read the offices?
22. What is the shape of `Notice.controller`? Is it a dict, a dataclass, or a contact object (OQ-3)?
23. Does `lawful_basis` stay `"legitimate_interests"` for OTHER (US) applications too?

**`GET /postings/{id}/privacy-notice`**
24. Is the caller always treated as the applicant? What do I return when the caller is someone S-7 would refuse with 403 (for example a recruiter, or the posting's owner)?
25. What does it return for closed or draft postings: 200 or 404?
26. What is the exact 401 body? Is it S-6's, unchanged?

**`POST /postings/{id}/applications`**
27. FastAPI/pydantic validates the body before auth runs. How do I return 401, 403 and 404 first? Should the body be parsed by hand or be optional?
28. A body that is malformed, not JSON, or has the wrong types (for example `"true"` as a string, or `1`): is that `notice_not_acknowledged` or FastAPI's default 422?
29. Are extra fields allowed or rejected?
30. Does the `notice` object in the 422 error include `posting_id` again, as the GET body does?
31. Existing S-7 and S-4 tests and fixtures create applications with no body. Under this change they would get 422, and I may not edit `tests/`. How should that be handled?
32. Does the acknowledgement check belong in the domain (`jobsboard.applications.apply` gets new parameters plus a new domain exception) or only in the API? What should the exception be called?
33. Should the success response and `GET /applications/{id}` also expose `notice_version`, `compliance_profile_version`, `notice_ack_at` and `lawful_basis`, or only `jurisdiction`?
34. Scope says "show the jurisdiction to recruiters". Which endpoints does that cover: only `GET /applications/{id}`, or recruiter lists too? Should applicants see it as well?
35. What format and time zone should `notice_ack_at` use?

**Data and migration**
36. Which migration mechanism should I use (Alembic, raw SQL, startup DDL)?
37. What are the column types and nullability? Is `jurisdiction` NOT NULL? Should `lawful_basis` have a CHECK constraint?
38. For rows that existed before the migration, does "empty" mean NULL or `''`? Is `lawful_basis` also left empty for those rows, or set to `"legitimate_interests"`?
39. When back-filling old rows, what do I do if the applicant, posting or office has been deleted or has no office?
40. Should R2 ("never changed") be enforced in the database (a trigger or immutable columns), or only in application code?

**Tests and process**
41. "Table tests for all 30 EEA codes and GB come with the build." `tests/` is off-limits, so who writes them, and where?
42. Who removes the skip markers from the AC-28, AC-29, AC-30 and AC-26 tests? Should AC-24, AC-25 and AC-27 stay skipped?
43. Is any of the S-16 apply-time behaviour shared with Warden's (AG-4) work in a way that could conflict, such as the order of the error checks?
