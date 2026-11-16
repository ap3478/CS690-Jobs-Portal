# Gap check reply: AG-8 (Herald)

Reply of a fresh Claude Code subagent (Claude Opus 5.5), 2026-11-16, given only `prompts/gap_check_prompt.md` and the full text of `AG-8.md` as it stood before this check, and told not to read any other file. Recorded verbatim. Verdicts are in `AG-8-gap-adjudication.md`.

---

These are the questions I would have to guess at to build AG-8 (Herald) from this doc alone. I have not answered them.

**Scope of the task and process**
1. Is this one task or several? The doc covers migration 0014, `emit`, the agent, the workflow and changes to three emitters. Which acceptance criterion comes first, which files may I change, and which check tells me to stop?
2. Is the doc approved for building? Its status says "designed only", and `AG-8.md` and `S-5.md` are not committed yet.
3. The contract tests in `tests/agents/test_ag8_notification.py` are "skipped until the build". Who removes those skip markers? AGENTS.md forbids me from removing them.
4. Does AC-10 in `tests/test_s5_manager_not_notified.py` already exist, and what does it call: the agent directly, an API endpoint, or the database?
5. Do the tests run against Postgres (needed for `jsonb` and real cascades) or SQLite?

**`emit()`**
6. What type is `data`, and is it required? Which keys does each event kind need, exactly?
7. The `file_refused` text needs `<filename>`, but §5 lists only "posting title, refusal reason, request id" for `data`. Where does the filename come from?
8. Is `kind` a string, an Enum, or a database CHECK or enum? What happens with an unknown kind, and which exception class does it raise?
9. What should `user_id` be for each kind? For `new_application`, is it null or the recruiter? For `erasure_done`, is it the requester? For `applied` and `file_refused`, is it the applicant even though the application already gives the applicant?
10. What type is the returned id (int or UUID)?
11. The caller commits and then starts the workflow. If the process crashes in between, the event is never processed. Is there a relay or sweep that picks up events with no run? D1 says the Conductor retries, but only for runs that were started.
12. What exactly is the call that starts the workflow (the Conductor's `start` signature with workflow and subject id)?

**Emitters**
13. Apply endpoint: does the application insert already share a session or transaction that I can emit into? In what order are the two events emitted, and does each get its own workflow?
14. `mark_refused`: does its signature change? Where does it get the application id, applicant, filename and title? It runs inside Porter's or Sentinel's Conductor-managed step, so who starts the notification workflow "after the commit"?
15. Can a refused upload exist before there is an application (a resume uploaded before applying)? If so, `application_id` is null. Who is the recipient then, and does R2 (remove the manager) still apply?
16. If the same document is refused again, is that a second event?
17. Sweeper: must `erasure_done` have `application_id = NULL` so the erasure itself does not cascade-delete the event? Do I emit an event at all for retention requests, or emit one that produces 0 recipients?
18. If the requester is the user being erased, the `notifications.user_id` foreign key to `users` points at someone who is gone. Should the notification still be written?

**Workflow and agent**
19. When the event row is gone, what exactly does "cancelled by the Conductor" record, and must my code do anything for it?
20. On a re-run, is `Notified.recipients` the number of intended recipients or the number of rows newly inserted (0)?
21. Are the title and other fields taken from the event's `data` captured at emit time, or looked up again at run time (for example if the posting was renamed)?
22. Is R2's "current" manager read at run time or at emit time? Where is `manager_id` stored (a column on `users`)?

**Data / migration 0014**
23. Is 0014 free? What is the migration format, and how are existing migrations written?
24. What are the id types? Which columns are NOT NULL, and what are the defaults (for example `created_at`)?
25. Does `notification_events.user_id` have a foreign key, and what is its `ON DELETE`?
26. What is the `ON DELETE` for `notifications.user_id`?
27. `notifications.application_id` cascades, so erasing an application also deletes the recruiter's `new_application` notice. Is that intended?
28. `ON DELETE SET NULL` on `event_id` means the unique (`event_id`, `user_id`) constraint no longer guards rows whose event is gone. Is that acceptable?
29. `erasure_requests.requester_id`: what type is it, does it reference `users`, is it nullable, and what is its `ON DELETE`? Do existing rows need a backfill? Which code sets it (the S-5 D4 endpoint), and is that code part of this task?
30. Which indexes are needed?

**Rules and text**
31. R3: where does `REFUSAL_MESSAGES` live? Does it have a key for Porter's empty-file reason and for each Sentinel reason? What is the fallback for an unknown reason?
32. R3: does the title or filename need quoting or escaping in the text? How is the request id formatted?
33. R1: what if the posting's `created_by` is null or deleted? What if the recruiter is also the applicant?
34. R2: does it apply to `erasure_done`, which has no application? What if the requester's manager is a recipient?
35. Should notices go to anyone else on the posting (co-owners or admins), or only `created_by`?

**API**
36. Is there an endpoint to read notifications? §2 says "write" only. If AC-10 or the UI needs one, what are the route, auth, response shape and error codes?

**Failure and retry**
37. Should a failed run raise or return an error, and what retry count or backoff does the Conductor apply to this workflow?
