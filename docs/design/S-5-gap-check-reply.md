# Gap check reply: S-5 (applying does not notify my current manager)

Reply of a fresh Claude Code subagent (Claude Opus 5.5), 2026-11-16, given only `prompts/gap_check_prompt.md` and the full text of `S-5.md` as it stood before this check, and told not to read any other file. Recorded verbatim. Verdicts are in `S-5-gap-adjudication.md`.

---

Here are the questions I would have to guess the answer to, grouped by section. I have not answered any of them.

**Scope and ownership**
1. Where does the R1 manager filter live: in Herald's code (AG-8), in S-5's own module, or in both? Which files am I allowed to change for this task?
2. Is Herald already built? If not, am I building Herald's four events as part of S-5, or only the filter and `GET /me/notifications`?
3. Am I meant to make the S-9 change in D4 (`erasure_requests.requester_id`)? If so, which S-9 files may I touch?
4. Am I also meant to build R4's deletion of notifications when an application is erased? It cites AG-9.
5. The AC-10 test is "skipped until the build". Who removes the skip marker? AGENTS.md says never to remove one to make code pass.
6. Which of Herald's contract tests in `tests/agents/test_ag8_notification.py` must pass for this task to count as done?

**`GET /me/notifications` response**
7. What type is `notification_id`: an integer, a UUID, or a string?
8. What format is `created_at`: ISO 8601, UTC, with or without a timezone suffix, and at what precision?
9. "Ties by `notification_id`": ascending or descending?
10. Are the `kind` values exactly `applied`, `new_application`, `file_refused` and `erasure_done`?
11. Is there any pagination or limit, or does it always return every notification?
12. If the user has none, is the answer 200 with an empty list? (I assume so, but the doc doesn't say.)
13. What is the exact JSON body for the 401? Is it the existing sign-in error shape?
14. Should the response include any other fields, such as an application or posting id? Or should those fields deliberately stay hidden?

**Texts (R3)**
15. What is the exact text of the `applied` notification?
16. What is the exact text of the `file_refused` notification?
17. Does "New application for <title>" end with a period? Is the title quoted?
18. Is the text fixed when the notification is written, or built when it is read? If the posting is renamed later, which title shows?
19. What does a notification show if its posting has been deleted?
20. What format is `<request_id>` in the `erasure_done` text?

**The manager rule (R1)**
21. Does "the manager" mean only the direct `manager_id`, or the whole management chain (skip-level managers too)?
22. Does R1 cover `erasure_done`? It "points at none", but it is about the applicant's request. Could the requester ever be someone other than the applicant, such as the manager?
23. When removing the manager leaves no recipients, should the notification be dropped silently? Or should the suppression be logged or audited somewhere?
24. Is Herald synchronous, firing in the same request as the event, or asynchronous? "Read when Herald runs" means different things in each case.
25. If `manager_id` points to a user who has been deactivated or deleted, should it still be excluded?
26. What if a user's `manager_id` is their own id, through bad data?
27. What if the applicant is the recruiter who created the posting? Do they get a `new_application` about themselves?
28. Which column on postings identifies "the recruiter who created the posting"? What happens if that user no longer exists or is no longer a recruiter?
29. Does `users.manager_id` already exist in the schema and test fixtures, or must I add it? If I add it, is it nullable, and does it have a foreign key?

**Erasure interaction (S-9 D6, D4, R4)**
30. What exactly counts as an application "being erased": a pending erasure request, one in progress, or both? Which table or flag do I check?
31. How does a notification record which application it points at? That depends on Herald's tables (AG-8 §5), which this doc doesn't reproduce.
32. When a retention erasure has `requester_id` null, does anyone get `erasure_done`, or is it skipped?
33. Ordering: must Herald read `requester_id` before S-9 nulls it, and in the same transaction? Who guarantees that order?
34. For erasure requests that are already pending before this change, how should `requester_id` be backfilled? Is a migration needed?

**Other**
35. Should notifications created before this feature (if any exist) be cleaned of manager recipients, or does R1 only apply from now on?
36. The doc's status is "designed only". Is the build approved now, and is AG-8 final? AG-8.md has uncommitted changes on this branch.
