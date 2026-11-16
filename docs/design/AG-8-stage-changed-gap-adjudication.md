# Gap check adjudication: AG-8 (Herald), revised for `stage_changed`

Each question from `AG-8-stage-changed-gap-check-reply.md` is marked **Real gap** (then decided in `AG-8.md`, `S-2.md` or `S-13.md`) or **Answered**. Adjudicated by Claude Code (Claude Opus 5.5) on 2026-11-16, for review by Aditya Pothuri. Q-1 and S-13 D1 to D3 were decided by Aditya before the check; no question needed a new decision from him.

| # | Verdict | Resolution |
| --- | --- | --- |
| 1 | Real gap | §9: one task with S-2 and S-13; the end check in S-2 §9. |
| 2 | Real gap | S-2 §9: files listed. |
| 3 | Real gap | §5: `0016` is written in the build (`0015` exists: Narrator); `notifications.kind` has no CHECK. |
| 4 | Real gap | §9: written in this design step, skipped; removed with Aditya's approval. |
| 5 | Real gap | S-2 §4: the map, keyed by the stage's value. |
| 6 | Real gap | §4: against the stored row. |
| 7 | Real gap | §4: applying uses `create`, not `save`. |
| 8 | Real gap | §4: forward or to Rejected only; no same-stage, system or applicant moves. |
| 9 | Real gap | §4: `save` reads them in its own session. |
| 10 | Real gap | §4: `datetime.now(UTC)`; nothing more. |
| 11 | Real gap | §4: serialized by the row lock; one event each; listed by `created_at`. |
| 12 | Real gap | §4: the value, for example `Rejected`. |
| 13 | Real gap | §4: every stage has a label; Rejected's is "Not progressing". |
| 14 | Real gap | §4 and S-13 §5: the stage moved from; absent for rows rejected before the build. |
| 15 | Real gap | §4: the key is left out. |
| 16 | Real gap | §4 and S-13 §4: `created_by`; `display_name` and `email`, both required. |
| 17 | Real gap | §4: the kind only. |
| 18 | Real gap | §4: a missing key fails the attempt (a bug). |
| 19 | Real gap | R3: by `stage`. |
| 20 | Real gap | R3: literal; no label ends in punctuation. |
| 21 | Real gap | §9: unchanged. |
| 22 | Answered | S-13 R3 already says so; §7 restates it. |
| 23 | Real gap | §7: the same line. |
