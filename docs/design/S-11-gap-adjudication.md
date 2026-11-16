# Gap check adjudication: S-11 (compare shortlisted candidates)

Each question from `S-11-gap-check-reply.md` is marked **Real gap** (then decided in `S-11.md`) or **Answered**. Section references are to the revised `S-11.md`. Adjudicated by Claude Code (Claude Opus 5.5) on 2026-11-16, for review by Aditya Pothuri. D1 to D4 were decided by Aditya before the check; no question needed a new decision from him.

| # | Verdict | Resolution in S-11.md |
| --- | --- | --- |
| 1 | Real gap | §9: build files listed. |
| 2 | Real gap | §9: AC-17 and the rule tests pass. |
| 3 | Real gap | §9: one task. |
| 4 | Real gap | §9: `tests/test_s11_rules.py`, with Aditya's approval. |
| 5 | Real gap | §4 Built on: the role exists. |
| 6 | Real gap | §4 Built on: one role per account. |
| 7 | Real gap | §4: the full 422 body. |
| 8 | Real gap | §4: `normalize_email`. |
| 9 | Real gap | §4: the same 422. |
| 10 | Real gap | §4: the key is required; `null` clears. |
| 11 | Real gap | §4: 404 `posting_not_found`. |
| 12 | Real gap | §4: 403 (role checked first). |
| 13 | Real gap | §4: `null` accepted; an unusable email rejects the whole create. |
| 14 | Real gap | §4: no (corrected at build time: AC-12 compares the create response with the employee view); recruiters see it on `GET /postings/{id}` and the `PUT` response. |
| 15 | Real gap | §4: never in the board list. |
| 16 | Real gap | §4: the key is left out. |
| 17 | Real gap | §4: 422. |
| 18 | Real gap | §4: still shown. |
| 19 | Real gap | §5: `ON DELETE SET NULL`; accounts are not erased. |
| 20 | Real gap | §5: Alembic `0013`. |
| 21 | Real gap | §4: 401, 403, 404. |
| 22 | Real gap | §4: the same body. |
| 23 | Real gap | §4: open and closed; no other states exist. |
| 24 | Real gap | §4: roles read at request time; the new role's rules apply. |
| 25 | Real gap | R4: 403 everywhere else; no endpoint changes. |
| 26 | Real gap | R1: `Interview` and `Offer`; no later stage exists. |
| 27 | Real gap | R1: `erasure_requested_at`. |
| 28 | Real gap | §4 Built on: read at request time. |
| 29 | Real gap | R2: a hiring manager cannot apply (Q-16). |
| 30 | Real gap | R2: scored or not, not being erased. |
| 31 | Real gap | R2: recruiters always see everyone. |
| 32 | Answered | S-6 OQ-1: postings cannot be edited; §4 restates it. |
| 33 | Answered | As 32; §4: the lists exactly as stored. |
| 34 | Real gap | §4: from `rank_applicants` (S-3 R2). |
| 35 | Real gap | §4: the stored integer. |
| 36 | Real gap | §4: `"Interview"` or `"Offer"`. |
| 37 | Real gap | §4: no `scores` row; no marker. |
| 38 | Real gap | §4 Built on: never empty. |
| 39 | Real gap | §4: the shown subset only. |
| 40 | Real gap | §4: called directly. |
| 41 | Answered | S-3 D5 (A-18): application id last; §4 restates it. |
| 42 | Real gap | §4: earliest applied, then application id. |
| 43 | Real gap | R6: one INFO line; no audit. |
| 44 | Real gap | R4: no writes. |
