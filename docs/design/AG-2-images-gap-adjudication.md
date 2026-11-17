# Gap check adjudication: AG-2 (Sentinel), revised for images

Each question from `AG-2-images-gap-check-reply.md` is marked **Real gap** (then decided in `AG-2.md` R5d or `S-14.md`), **Answered**, or **Answered (built)**: the checker saw the whole doc, so many questions were about rules R1 to R8 that were built and gap-checked on 2026-11-15 (`AG-2-gap-adjudication.md`, `security_scan.py`) and that S-14 does not change; those are not reopened here. Adjudicated by Claude Code (Claude Opus 5.5) on 2026-11-16, for review by Aditya Pothuri. No question needed a new decision from Aditya.

| # | Verdict | Resolution |
| --- | --- | --- |
| 1 | Answered (built) | Unchanged by S-14; the 2026-11-15 adjudication (`AG-2-gap-adjudication.md`). |
| 2 | Real gap | §4 Built on: Pillow joins with S-14 D5. |
| 3 | Real gap | S-14 §9: image contract tests in `tests/agents/test_ag2_security_scan.py`, rule tests (no new AC). |
| 4 | Answered (built) | AC-31 in `tests/test_s18_workflow.py` (passes since 2026-11-16). |
| 5 | Real gap | S-14 §4: `jobsboard.documents.REFUSAL_MESSAGES`; `image_too_large` added there. |
| 6 | Real gap | S-14 §4 and AG-1 R1: those six only. |
| 7 | Answered (built) | The agent contract (`AgentResult` statuses), built. |
| 8 | Answered (built) | Porter sets it (AG-1 R4); R8 reads the stored row. |
| 9 | Answered (built) | Unchanged by S-14 (2026-11-15 adjudication). |
| 10 | Real gap | S-14 §4: 10 MB for every type. |
| 11 | Answered (built) | Unchanged by S-14 (2026-11-15 adjudication). |
| 12 | Answered (built) | Unchanged by S-14 (2026-11-15 adjudication). |
| 13 | Answered (built) | Unchanged by S-14 (2026-11-15 adjudication). |
| 14 | Answered (built) | Unchanged by S-14 (2026-11-15 adjudication). |
| 15 | Answered (built) | Unchanged by S-14 (2026-11-15 adjudication). |
| 16 | Answered (built) | Unchanged by S-14 (2026-11-15 adjudication). |
| 17 | Answered (built) | Unchanged by S-14 (2026-11-15 adjudication). |
| 18 | Answered (built) | Unchanged by S-14 (2026-11-15 adjudication). |
| 19 | Answered (built) | Unchanged by S-14 (2026-11-15 adjudication). |
| 20 | Answered (built) | Unchanged by S-14 (2026-11-15 adjudication). |
| 21 | Answered (built) | Unchanged by S-14 (2026-11-15 adjudication). |
| 22 | Answered (built) | D4, unchanged by S-14. |
| 23 | Real gap | R5d: `MAX_IMAGE_PIXELS` = 40,000,000 once in `jobsboard.images`; our header check refuses first; the bomb error and warning are `corrupt` inside the decode check. |
| 24 | Real gap | R5d: `corrupt` (the size check runs first). |
| 25 | Real gap | R5d: `corrupt`. |
| 26 | Real gap | R5d: MPO passes; first frame. |
| 27 | Real gap | R5d: zero → `corrupt`; modes allowed. |
| 28 | Real gap | R5d: allowed and left as they are. |
| 29 | Real gap | R5d: strict; the same as S-14 D3. |
| 30 | Answered (built) | Unchanged by S-14 (2026-11-15 adjudication). |
| 31 | Answered (built) | Unchanged by S-14 (2026-11-15 adjudication). |
| 32 | Answered (built) | Unchanged by S-14 (2026-11-15 adjudication). |
| 33 | Answered (built) | Unchanged by S-14 (2026-11-15 adjudication). |
| 34 | Answered (built) | Unchanged by S-14 (2026-11-15 adjudication). |
| 35 | Answered (built) | Unchanged by S-14 (2026-11-15 adjudication). |
| 36 | Answered (built) | D5, unchanged by S-14. |
| 37 | Answered (built) | Unchanged by S-14 (2026-11-15 adjudication). |
