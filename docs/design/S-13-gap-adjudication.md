# Gap check adjudication: S-13 (a rejection notice with the stage reached and whom to ask)

Each question from `S-13-gap-check-reply.md` is marked **Real gap** (then decided in `S-13.md`, `S-2.md` or `AG-8.md`) or **Answered**. Adjudicated by Claude Code (Claude Opus 5.5) on 2026-11-16, for review by Aditya Pothuri. D1 to D3 were decided by Aditya before the check; no question needed a new decision from him. While adjudicating, a wrong statement in the revised doc was caught against S-1's code: Offer cannot move to Rejected (Q-3); R5 says so.

| # | Verdict | Resolution |
| --- | --- | --- |
| 1 | Real gap | §4 Built on: `users.display_name` and `users.email` (the only email). |
| 2 | Real gap | §4 Built on: a user id. |
| 3 | Real gap | §4 Built on: both required; accounts are never deleted. |
| 4 | Real gap | §4 Built on: postings are never reassigned. |
| 5 | Real gap | §4 Built on: closed postings keep it; postings are never deleted. |
| 6 | Real gap | §7: impossible (Q-16). |
| 7 | Real gap | §4: exactly `{display_name, email}`. |
| 8 | Real gap | §5 and S-2 §4 Built on: Applied, Screened, Interview (Offer cannot be rejected). |
| 9 | Answered | S-2 §4 defines the map. |
| 10 | Real gap | §5: the internal value. |
| 11 | Real gap | §5: a CHECK. |
| 12 | Real gap | R5: refused by S-1 today (Q-3). |
| 13 | Real gap | §4 Built on: refused with 409. |
| 14 | Real gap | S-2 §4 Built on: none. |
| 15 | Real gap | §5: Alembic `0016`. |
| 16 | Real gap | §5: no history exists; null. |
| 17 | Real gap | §5: only the SQL store. |
| 18 | Real gap | §4 Built on: one transaction per request already. |
| 19 | Real gap | AG-8 §4: flat keys in the event; the notice is text. |
| 20 | Real gap | AG-8 R3. |
| 21 | Real gap | AG-8 §4: keys left out. |
| 22 | Answered | AG-8 §5: built (S-5); `notifications.py`. |
| 23 | Real gap | §4: the applicant only. |
| 24 | Real gap | AG-8 §7: no manager notice exists; the applicant is the only recipient. |
| 25 | Real gap | §5: never. |
| 26 | Real gap | §4: only `GET /me/applications`. |
| 27 | Real gap | §4: never returned. |
| 28 | Real gap | R4: already limited. |
| 29 | Real gap | R4: no error case. |
| 30 | Real gap | S-2 §4: built in the same task. |
| 31 | Real gap | §9: rule tests in `tests/test_s13_rules.py`, added by the build with Aditya's approval. |
| 32 | Real gap | §9 and S-2 §9: the end check and files. |
