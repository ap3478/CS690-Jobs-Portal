# Gap check adjudication: S-9 (right to erasure)

Each question from `S-9-gap-check-reply.md` is marked **Real gap** (then decided in `S-9.md`) or **Answered**. Section references are to the revised `S-9.md`. Adjudicated by Claude Code (Claude Opus 5.5) on 2026-11-16, for review by Aditya Pothuri. Decisions taken by Aditya in the session are marked **(Aditya)**.

| # | Verdict | Resolution in S-9.md |
| --- | --- | --- |
| 1 | Real gap | D5 **(Aditya)**: any stage; nothing is refused for stage. |
| 2 | Real gap | D7 **(Aditya)**: built now, in the worker; `origin = "retention"`, no requester, not readable by GET. |
| 3 | Real gap | D8 **(Aditya)**: one error log and one email to `ALERT_EMAIL_TO`; a new run every 10 minutes while the last failed; stays `pending`. |
| 4 | Real gap | §4: cancelling after the commit; on failure 500, the request stands, Sweeper cancels again. |
| 5 | Real gap | §4: a repeat cancels again. |
| 6 | Real gap | D3: order of checks; an erased application is 404 first. |
| 7 | Real gap | §4: the loser's whole transaction rolls back; 202 with the winner's request. |
| 8 | Real gap | §4: 32-hex UUID. |
| 9 | Real gap | §4: ISO 8601 UTC, `+00:00`, microseconds; `deadline_at = requested_at + ERASURE_MAX_MINUTES`. |
| 10 | Real gap | §4: POST only starts the workflow; the worker runs it; `run_inline` is for tests. |
| 11 | Real gap | D3: role first (403), ownership second (404). |
| 12 | Real gap | §4: applicant role only (403 otherwise); non-requesters 404. |
| 13 | Real gap | §4: `null` while pending. |
| 14 | Real gap | §3: key rotation out of scope. |
| 15 | Real gap | §5: domain prefixes, UTF-8, lowercase hex (D2). |
| 16 | Real gap | §4: read on first use, `SettingsError` → 500 with nothing stored; tests set a key in `conftest.py`. |
| 17 | Real gap | §4: constants in `settings.py`; tests call the functions directly. |
| 18 | Real gap | §4: Alembic, `0012`. |
| 19 | Real gap | §5: plain column; Sweeper nulls it in its transaction. |
| 20 | Real gap | §5: the application's frozen jurisdiction and the posting office's legal entity, copied at request time. |
| 21 | Real gap | §5: float, `completed_at − requested_at`. |
| 22 | Real gap | AG-9 R7. |
| 23 | Real gap | §5: kept; they hold only the request id, counts and the jurisdiction. |
| 24 | Real gap | AG-9 §5: the list is complete for what is built; §3 and R7 for logs. |
| 25 | Real gap | D6 **(Aditya)**: uploads and stage changes 409 `erasure_pending`; no new runs. |
| 26 | Real gap | AG-9 §4, §5: by key prefix; uploads refused while pending (AG-9 D2). |
| 27 | Real gap | D6 **(Aditya)**: hidden from the request on, including the applicant's own list. |
| 28 | Real gap | §7: no review queue beyond the workflow page; nobody is notified. |
| 29 | Real gap | R3: no run has the application as its subject. |
| 30 | Real gap | D4: no email. |
| 31 | Real gap | R2: one record, `objects_deleted = 0`. |
| 32 | Answered | AGENTS.md: a team member removes skips; §9 restates it (with Aditya's approval). |
| 33 | Real gap | §9: build files listed; S-9 and AG-9 are built together. |
| 34 | Real gap | §4: PostgreSQL. |
