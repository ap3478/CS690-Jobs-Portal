# Gap check reply: S-9 (right to erasure)

Reply of a fresh Claude Code subagent (Claude Opus 5.5), 2026-11-16, given only `prompts/gap_check_prompt.md` and the full text of `S-9.md` as it stood before this check, and told not to read any other file. Recorded verbatim. Verdicts are in `S-9-gap-adjudication.md`.

---

These are the questions I would have to guess at to build S-9 from this doc alone. I'm not answering any of them. Per the instructions, I read no files and used no tools.

**Already open in §8 (I would stop on these)**
1. OQ-1: Can an applicant ask for erasure at any stage, for example at Offer? If there is a limit, which status code and error body does a refused request get?
2. OQ-2: Is the retention trigger built now? If it is, what goes in `requester_hash` when nobody asked, and how does that requester read the request?
3. OQ-3: What happens when `deadline_at` passes and the request isn't done? Is there a status besides `pending`/`done`, an alert, or a retry?

**POST `/applications/{id}/erasure`**
4. Does `cancel_runs_for_subject` run inside the same transaction as the insert, or after the commit? If it fails partway, do we still return 202, roll back, or return 5xx?
5. When a repeat request comes in while one is pending, does the endpoint call `cancel_runs_for_subject` again? This matters for document runs started after the first request.
6. What order are the checks in: own application, then pending request? If the application is missing but a pending request for it exists (not expected), which wins?
7. When two requests arrive at once and one hits the partial unique index, should I catch the error and return the existing pending request? Must the losing transaction also undo its workflow `start`?
8. What is the format of `request_id`: UUID, integer or string?
9. What is the timestamp format: ISO 8601, UTC, with a `Z` or an offset, and what precision? Is `deadline_at` exactly `requested_at + ERASURE_MAX_MINUTES`?
10. When is `run_inline` used? Should POST run the erasure workflow inline (in tests, in dev, always), or only start it and leave it to a worker?
11. Should POST check the role first (recruiter → 403 `forbidden`) and ownership second (→ 404)? Or does a recruiter also get 404?

**GET `/erasure-requests/{id}`**
12. Is GET limited to the applicant role, so a recruiter gets 403, or open to any signed-in user, so non-owners get 404?
13. While the request is pending, is `completed_at` returned as `null` or left out?
14. Ownership is checked by recomputing the HMAC of the current user's id. What happens to old requests if `ERASURE_HASH_KEY` is rotated? Is rotation in scope?

**Hashing and settings**
15. What exactly goes into the HMAC: `str(id)` as UTF-8, or a prefix or domain tag so that `subject_hash` and `requester_hash` can't collide? Lowercase hex?
16. If `ERASURE_HASH_KEY` is missing, should the app fail at startup or at request time, and with what error? How do tests supply it (env var, fixture, test default)?
17. Is `ERASURE_MAX_MINUTES` a constant or an environment override? Should tests override it or use a fake clock?

**Data and migration**
18. How are migrations done in this repo (Alembic, raw SQL, `create_all`), and what is the naming convention?
19. Is `erasure_requests.application_id` a foreign key, for example `ON DELETE SET NULL`, or a plain column? Who sets it to null, and is that in Sweeper's delete transaction?
20. Where do `jurisdiction` and `legal_entity` come from: the posting, its office, or the application? Are they copied when the request is made? Is jurisdiction an enum limited to UK/EU/OTHER?
21. Is `seconds_taken` an int or a float, and is it measured from `requested_at` or from when Sweeper starts?
22. What do `rows_deleted` and `objects_deleted` count? Do they include the erasure run's own rows, and the `erasure_requests` update?
23. The erasure workflow's own run, steps and jobs have the request id as subject, and their payload may hold the application id. Are they kept, scrubbed or deleted when done? R2 says "no table holds a row for the application".
24. Is the AG-9 §5 list complete? What about notes, messages, interviews, offers, stage history, email outbox, notifications, review queues, and other audit or event logs? Are server logs that contain ids in scope?

**Behaviour while a request is pending**
25. While a request is pending, can the applicant still upload documents, edit the application or withdraw? Can a recruiter change the stage? Can new workflows start for the application? If any of these are refused, with what error?
26. If a document upload or scan finishes after the request (in `uploads/` or `quarantine/`), how does it get erased? Does Sweeper find objects by key prefix or by document rows? How are objects with no row yet found?
27. Is the application hidden from the recruiter or from downloads as soon as it is requested, or only when Sweeper commits? §7 says it stays visible until the commit. Does the applicant's own list still show it while pending?
28. When a run that is paused for review is cancelled, should anything happen to the review item or notify the reviewer?
29. Should runs whose subject is the application itself, not a document (S-7, AG-4 to AG-6), also be cancelled when the request is made, or only document runs?
30. Should the applicant or recruiter be notified (by email or otherwise) when erasure is done?
31. What should happen with an application that has no documents? Does it still get one audit record with `objects_deleted = 0`?

**Tests and process**
32. Who removes the skip markers on `test_s9_erasure.py`, `test_s18_workflow.py` AC-33 and `test_ag9_erasure.py`? AGENTS.md forbids me from removing them "to make code pass", so may I unskip them as part of the build?
33. Is building Sweeper (AG-9) part of this task, or only the S-9 API, table and cancellation? Which files am I allowed to change?
34. Which database is the target? The partial unique index needs SQLite or Postgres support, and concurrency behaviour differs between them.
