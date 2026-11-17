# Agent design doc AG-8: Herald (notification)

**Stories:** S-5, S-2, S-13. **Owner:** Aditya. **LLM:** no.
**Status:** built 2026-11-16 for the four S-5 events (contract tests pass; migration 0014); `stage_changed` (S-2, S-13) built 2026-11-16 (migration 0016). Gap-checked 2026-11-16: `AG-8-gap-check-reply.md`, `AG-8-gap-adjudication.md`; for `stage_changed`: `AG-8-stage-changed-gap-check-reply.md`, `AG-8-stage-changed-gap-adjudication.md`. Contract: `docs/design/architecture.md` §4.1.

## 1. Problem
Applicants want to know their application went through (E-1, E-8) and must never have their current manager told (E-8, E-10). Recruiters want to know a posting has a new applicant.

## 2. Scope
Write in-app notifications for five events: `applied`, `new_application`, `file_refused`, `erasure_done` (S-5 D1), and `stage_changed` (S-2, S-13; added 2026-11-16, design step for S-2 and S-13). S-5 owns the list endpoint `GET /me/notifications`.

## 3. Non-goals
- No email or chat delivery; no notice to managers at any stage (Q-7); no recruiter notice of refused files (Q-14); no read state (S-5 D3).

## 4. Interface
**Built on:** the agent contract (synchronous `run(input, ctx) -> AgentResult`; Pydantic models; the agent opens its own `transaction()`; an exception is a failed attempt, Conductor R2: 3 attempts, waits of 10 s and 60 s); the Conductor (input builders `(subject_id, outputs)`, `subject_exists(session, subject_id)`, R6: a run whose subject is gone is cancelled and runs nothing); PostgreSQL (tests too), Alembic migrations; `users.manager_id` (nullable, foreign key to `users`); `postings.created_by` (never null; only recruiters create postings); `jobsboard.documents.REFUSAL_MESSAGES` (one message per refusal reason, Porter's `empty` included).

- **Events (outbox).** `jobsboard.notifications.emit(session, kind: str, *, application_id: str | None = None, user_id: str | None = None, data: dict[str, str]) -> str` inserts a `notification_events` row **and queues its `notification` run** (through a new Conductor helper `start_in(session, workflow, subject_id, *, now)`, the same rows `start` writes but in the caller's transaction), so an event is never left without a run, even if the process stops after the commit. Unknown kinds raise `ValueError`. Returns the event id (32-hex UUID). Data keys: `applied` and `new_application` `{title}`; `file_refused` `{title, filename, reason}`; `erasure_done` `{request_id}`; `stage_changed` `{title, stage, label}` (`stage` is the stage's value, for example `Rejected`; `label` is `APPLICANT_STAGE_LABELS[stage]`, so "Not progressing" for Rejected), plus `{contact_name, contact_email}` when the stage is Rejected, and `last_label` only when there is one (the key is left out otherwise, as `data` holds strings only). `emit` checks only the kind; Herald reading a missing key fails the attempt (a bug, never a normal case). Values are captured when the event is emitted (postings cannot be renamed or deleted).
- **Emitters.**
  - The apply endpoint, in the transaction that creates the application: `applied`, then `new_application`, each with `application_id` (two events, two runs).
  - `mark_refused` in `db/documents.py` (Porter and Sentinel), in the agent's transaction, only when the document becomes refused (not already refused): `file_refused` with `application_id`, reading the document's file name and the posting's title. Every document belongs to an application (S-8).
  - `SqlApplicationStore.save` (S-1's only place a move is saved), in the move's transaction, when the stored stage differs from the new one: `stage_changed` with `application_id` (every move, S-2 D2). Applying creates the row through `create`, not `save`, so applying sends `applied` only. S-1 allows only forward moves and moves to Rejected, and since S-10 to Withdrawn (A-21), never out of Rejected or Withdrawn; there are no system or applicant moves. `save` reads the posting's title and, for Rejected, the recruiter's `display_name` and `email` in its own session, and records `stage_before_rejection` (S-13). The run is queued with the clock `datetime.now(UTC)`. Concurrent moves of one application are serialized by the store's row lock; each move emits one event; notices are listed by `created_at`, so a retried run does not reorder them.
  - Sweeper's completing transaction: `erasure_done` with `application_id = None` and `user_id` = the request's `requester_id`, read before the request clears it. No event for a retention request (no requester).
- `jobsboard.agents.notification.NotificationAgent`, `name = "notification"`. Workflow `NOTIFICATION_WORKFLOW = [notification]` in `jobsboard.orchestrator.notification_workflow` (imported by the API and the worker); `subject_exists`: the event row exists. Input `NotificationInput{event_id}`. Output `Notified{event_id, recipients: int}`: the number of recipients after R2 (the same on a re-run).

## 5. Data
Migration `0014` (Alembic):
- `notification_events`: `id` (32-hex, primary key), `kind` (CHECK in the kinds; migration `0016` replaces the CHECK to add `stage_changed`; `notifications.kind` has no CHECK), `application_id` (nullable, foreign key `ON DELETE CASCADE`, indexed), `user_id` (nullable, foreign key to `users` `ON DELETE CASCADE`), `data` (jsonb, not null), `created_at` (not null, default now).
- `notifications`: `id` (bigint identity), `event_id` (not null, foreign key `ON DELETE CASCADE`), `user_id` (not null, foreign key to `users` `ON DELETE CASCADE`), `application_id` (nullable, foreign key `ON DELETE CASCADE`), `kind`, `text`, `created_at` (not null, default now); unique (`event_id`, `user_id`); index (`user_id`, `id`).
- `erasure_requests.requester_id` (nullable, 32-hex, foreign key to `users` `ON DELETE SET NULL`; set by S-9's request for applicant requests, cleared by Sweeper when done; no backfill: requests pending at migration time get no `erasure_done`).

Erasing an application deletes its events and notifications, including the recruiter's `new_application` notice (S-5 R4). Accounts are never deleted by erasure (S-9 §3).

## 6. Rules
- **R1 (recipients).** `applied`, `file_refused` and `stage_changed`: the application's applicant; `new_application`: the posting's `created_by`; `erasure_done`: the event's `user_id` (the requester, always the applicant, S-9 R5). Only these: no co-owners or admins.
- **R2 (never the manager; S-5 R1).** For an event with an application, the applicant's current direct `manager_id` (read when Herald runs) is removed from the recipients. A recruiter cannot be the applicant (only applicants apply, Q-16). If no recipient is left, nothing is written; the run is `ok` with `recipients = 0` and one INFO log line with the event id and count only.
- **R3 (text, fixed when written).** `applied`: `Your application for {title} was received.` `new_application`: `New application for {title}.` `file_refused`: `Your file {filename} for {title} was refused: {REFUSAL_MESSAGES[reason]}.` (unknown reason: `file refused`). `erasure_done`: `Your erasure request {request_id} is complete.` `stage_changed`: `Your application for {title} is now: {label}.`; when the stage is Rejected (by `stage`, not by the label): `Your application for {title} is now: Not progressing. You reached: {last_label}. For feedback, contact {contact_name} ({contact_email}).` (the `You reached: …` sentence is left out when `last_label` is absent). Labels are applied literally; none ends in punctuation. No quoting; the applicant is never named to anyone else.
- **R4 (idempotent).** One notification per (event, user), by the unique key; a re-run inserts nothing new.
- **R5 (gone).** If the event's application was erased, its event row is gone (cascade) and the Conductor cancels the run (R6); Herald's code does nothing for it.

## 7. Edge cases
- The recruiter who created the posting is the applicant's manager (R2: no `new_application`).
- An applicant with no manager; a manager id equal to the applicant's own (bad data: removed by R2, so nothing is written).
- A retention erasure (no event).
- A rejection where the posting's recruiter is the applicant's manager: the applicant is the only recipient, so R2 removes nobody, and the text still names the recruiter as the contact (S-13 R3: R2 is about recipients, not text). If a `stage_changed` run ends with no recipients (bad data), the same INFO line is logged.
- An upload refused by Porter (empty file) or by Sentinel (malware, type, encryption, damage, zip bomb, active content); a refused document is never refused twice.

## 8. Decisions (D) and open questions (OQ)
- D1 (2026-11-16). Events go through an outbox and a one-step workflow queued in the same transaction, so a failed notification never fails the apply, the scan or the erasure, is retried by the Conductor, and is never lost.
- OQ-1 (Q-1). Answered 2026-11-16 by A-19 (labels: `settings.APPLICANT_STAGE_LABELS`, S-2) and A-20 (visible at once; the rejection names the posting's recruiter, S-13).
- OQ-2 (Q-7). If and when to tell the manager. Do not build it. Stop and ask.
- OQ-3 (Q-14). Who besides the applicant hears about a refused file. Stop and ask.

## 9. Acceptance tests
AC-10 in `tests/test_s5_manager_not_notified.py` (it applies through the API, runs the queued notification runs inline, and reads `GET /me/notifications`). Contract tests `tests/agents/test_ag8_notification.py`. Both written in the design step and skipped until the build; skips are removed with Aditya's approval (AGENTS.md). The build is one task with S-5: it ends when AC-10 and the contract tests pass. Build files: migration `0014`, `notifications.py`, `agents/notification.py`, `orchestrator/notification_workflow.py`, `orchestrator/runner.py` (`start_in`), `db/documents.py` (`mark_refused`), `agents/erasure.py`, `erasure.py` (`requester_id`), `applications.py` or `api.py` (apply), `api.py` (list endpoint), `worker.py` (import). AC-5 (S-2) and AC-19 (S-13) are in their own test files; Herald's `stage_changed` contract tests are added to `tests/agents/test_ag8_notification.py` (written in this design step, each skipped), and their skips are removed with Aditya's approval. `stage_changed` is one build task with S-2 and S-13 (S-2 §9 lists the files and the end check). `GET /me/notifications` is unchanged.
