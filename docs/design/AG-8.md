# Agent design doc AG-8: Herald (notification)

**Stories:** S-2, S-5. **Owner:** Aditya. **LLM:** no.
**Status:** designed only. Contract: `docs/design/architecture.md` §4.1.

## 1. Problem
Applicants are left on "Submitted" for weeks (E-1, E-2), and must never have their current manager told when they apply (E-8, E-10).

## 2. Scope
Write in-app notifications for stage changes, refused files and finished erasures.

## 3. Non-goals
- No email or chat delivery; no notice to managers at any stage (Q-7).

## 4. Interface
`jobsboard.agents.notification.NotificationAgent`, `name = "notification"`. Input `Event{kind: Literal["stage_changed", "file_refused", "erasure_done", "applied"], application_id, data}`. Output `Notified{user_ids: list[str]}`.

## 5. Data
Inserts `notifications` rows (user_id, kind, body, created_at), keyed by (event id, user id) so a re-run adds nothing.

## 6. Rules
- **R1 (S-5).** For `applied`, the applicant's `manager_id` is never a recipient (AC-10).
- **R2 (S-2).** Stage text uses `APPLICANT_STAGE_LABELS[stage]` (AC-5; Q-1).
- **R3.** `file_refused` goes to the applicant; whether the recruiter is told waits on Q-14.
- **R4 (idempotent).** One notification per (event, user).

## 7. Edge cases
- The recruiter is also the applicant's manager; an applicant with no manager.

## 8. Decisions (D) and open questions (OQ)
- OQ-1 (Q-1). Applicant stage labels. Stop and ask.
- OQ-2 (Q-7). If and when to tell the manager. Do not build it. Stop and ask.
- OQ-3 (Q-14). Who hears about a refused file. Stop and ask.

## 9. Acceptance tests
AC-5 `tests/test_s2_applicant_status.py`, AC-10 `tests/test_s5_manager_not_notified.py` (not yet written). Contract tests in `tests/agents/test_ag8_notification.py`.
