# Gap check adjudication: S-10 (Withdrawn recorded separately from Rejected)

Each question from `S-10-gap-check-reply.md` is marked **Real gap** (then decided in `S-10.md`) or **Answered**. Adjudicated by Claude Code (Claude Opus 5.5) on 2026-11-16, for review by Aditya Pothuri. A-21 was decided by Aditya before the check; no question needed a new decision from him. The adjudication found two places in the code that test for Rejected and must treat Withdrawn the same way (uploads and the ranked list): `CLOSED_STAGES` covers both.

| # | Verdict | Resolution in S-10.md |
| --- | --- | --- |
| 1 | Real gap | §4: 401, 403, 404 (missing, not theirs, or being erased), then 409. |
| 2 | Real gap | §4: S-1's `forbidden` body. |
| 3 | Real gap | §4: `from_stage` the current stage, `to_stage` "Withdrawn". |
| 4 | Real gap | §4: ignored, with or without a Content-Type. |
| 5 | Real gap | §4: exactly S-1's four fields. |
| 6 | Real gap | §4 Built on: `erasure_requested_at`; an erased application is also 404, the same body. |
| 7 | Real gap | §4 Built on: any recruiter, as every S-1 move. |
| 8 | Real gap | §4: stays 403. |
| 9 | Real gap | §4: last, after Rejected. |
| 10 | Real gap | §4: `CLOSED_STAGES` for uploads and the ranked list; Rejected-only places listed. |
| 11 | Real gap | §4 Built on and R4: whatever the stage (checked in the code). |
| 12 | Real gap | §4: no change. |
| 13 | Real gap | §4: none. |
| 14 | Real gap | §4 Built on: always present, after Rejected. |
| 15 | Real gap | §4: `last_stage_reached` and `feedback_contact`. |
| 16 | Real gap | §5: cannot be set (Rejected is final). |
| 17 | Answered | S-13 §5: only for Rejected; §4 restates it. |
| 18 | Real gap | §4: captured when emitted; postings are never edited. |
| 19 | Real gap | §4: every `stage_changed` already goes to the applicant only. |
| 20 | Real gap | §5: no history table; the API logs id and role (a known gap). |
| 21 | Real gap | §5: downgrade refuses. |
| 22 | Real gap | §5: `down_revision` `0017`; PostgreSQL, no batch mode. |
| 23 | Real gap | §4 Built on: the store's `get` already locks (`FOR UPDATE`); the endpoint uses `move_stage`. |
| 24 | Real gap | §9: both paths for R2 and R3; the R6 setup named. |
| 25 | Real gap | §9: stop for that test only and carry on. |
