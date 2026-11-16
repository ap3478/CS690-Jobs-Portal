# Gap check reply: AG-9 (Sweeper)

Reply of a fresh Claude Code subagent (Claude Opus 5.5), 2026-11-16, given only `prompts/gap_check_prompt.md` and the full text of `AG-9.md` as it stood before this check, and told not to read any other file. Recorded verbatim. Verdicts are in `AG-9-gap-adjudication.md`.

---

These are the questions I would have to guess the answer to if I built AG-9 from this doc alone. I have not answered any of them.

**Contract and wiring**
1. What does `AgentResult` look like? What are its status values (ok / retry / fail?), and how is `ErasureReport` carried in it? Does the R5 "do nothing" path return plain ok with zero counts?
2. What is in `ctx`? How does the agent get the storage instance, the DB `transaction()`, a clock, and the Conductor's `cancel_runs_for_subject`?
3. What is the exact signature of `cancel_runs_for_subject`? Does it take one document id per call? Does it commit on its own, outside the agent's transaction? Does it return anything?
4. Workflow runs have no foreign key to their subject. How do I find "runs whose subject is one of its documents"? Is matching on the subject id enough, or do runs also record a subject type or workflow name? Could a document id ever equal the id of some other kind of subject?
5. What is the expected signature of the input builder, and where does it live? Does `subject_exists` take a session/connection or use `ctx`?
6. Is "cancelled runs record nothing further" (R6) already in the Conductor, or is it part of this task?
7. Which files am I allowed to change? AGENTS.md says to change only what the task prompt names, and this prompt names none. Do I remove the skip markers on `tests/agents/test_ag9_erasure.py`, given that AGENTS.md forbids removing skip markers?

**Scope of deletion**
8. Is the list of tables exhaustive? Are there other tables that reference an application or a document without a cascade, such as S-3 ranking data, review decisions, notifications or messages?
9. Are there workflow runs whose subject is the application itself rather than a document, for example scoring or ranking? Are those cancelled and deleted too?
10. Can a document be shared across applications or attached to the account (for example, one resume reused)? If so, does erasure delete it?
11. Are the cascades actually declared in the schema, and are foreign keys enforced (for example SQLite `PRAGMA foreign_keys`)? Or must I delete the child rows explicitly?
12. Does "every workflow run" include finished and already-cancelled runs, or only the ones that were cancelled?

**Storage**
13. What exact prefix string goes to `delete_prefix`? Is it with a trailing slash? Without one, application `12` would also match `123`.
14. Which exception counts as a "storage error" for returning `retry`? Is a missing prefix a 0 count or an error?
15. If an upload lands after the storage delete but before the DB transaction, the file has no row pointing at it. Should uploads be blocked while a request is pending, or should storage be swept again after the transaction?

**Counts and timing in the report**
16. What does `rows_deleted` count? Only the `applications` row, or every cascaded row too (documents, findings, skills, extractions, scores, runs, steps, jobs)? If cascaded rows count, do I count them before the delete?
17. Is `objects_deleted` only from the successful attempt? Objects removed by an earlier failed attempt would then be missing from the count.
18. What does `seconds_taken` measure: from the request's creation, or from the start of the agent run? Which clock do I use (an injectable one for tests)?
19. Where does `jurisdiction` come from (the request row, the application, the posting, the legal entity)? What type is it: an enum of UK / EU / OTHER, or a string? The same questions apply to the legal entity.

**Audit record and anonymity**
20. What exactly is the "keyed subject hash"? What is hashed (application id, applicant id, email)? Which algorithm (HMAC-SHA256?), and which encoding? Where does the key come from (which env var or setting), and what happens if it is missing?
21. What are the `erasure_audit` columns, and do they already exist from S-9? Which "times" go in (requested_at, completed_at, started_at)? Which counts?
22. How do I make sure only one audit row is written? Is there a unique constraint on `request_id`, or do I check for an existing row?
23. In the R5 path where the application is already gone, how do I compute the subject hash, jurisdiction and legal entity for the audit row? Should that path write an audit row at all?
24. Can error messages be logged when a storage call fails? They may contain paths that include the application id.

**Rules R1, R2 and R5**
25. How is the application row "locked"? Which database is it? SQLite has no `SELECT ... FOR UPDATE`. What happens on a lock timeout: retry or fail?
26. Should a database error (not a storage error) return `retry`, or fail at once?
27. In R5, does the agent still cancel runs and delete storage prefixes in case anything is left over, or does it skip everything?
28. What request statuses exist besides `pending` and `done` (failed, cancelled)? After 3 failed attempts, is anything recorded on the request (attempt count, last error), or does it just stay `pending`? Is anyone alerted?
29. Two pending requests can exist for the same application. Should the second create its own zero-count audit row?
30. Does the agent read `ERASURE_MAX_MINUTES` at all? Where is it configured (env var or settings module)? Should it log or flag a breach, or is all of that waiting on S-9 OQ-3?

**Edge cases in §7**
31. What should a recruiter viewing the application during or after erasure see: a 404, an error body, or something else? Is that part of this task?
32. When a run paused for review is cancelled, is it also removed from a reviewer queue, or is anyone notified?
33. Does OQ-1 (the retention trigger) affect anything in this build, or is it out of scope until answered?
