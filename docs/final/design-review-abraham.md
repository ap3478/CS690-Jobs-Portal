# Design-doc review: AG-1, AG-2, AG-3, AG-9, S-8, S-9 (Abraham Eapen)

LEDGER entry 25 asked each team member to review the design docs they own. Abraham Eapen owns
AG-1 (Porter), AG-2 (Sentinel), AG-3 (Scribe), S-8 (resume upload) and S-9 (erasure). AG-9
(Sweeper) was his and is now Aditya's. He reviewed them on 2026-12-05 with Claude Code
(LEDGER entry 103). Each doc was compared with the code and migrations on branch
`abraham/contract-check` (`3a2fdf5`), and every change went into the doc only. No code or test
changed.

## What was checked

- §4 interfaces (inputs, outputs, `detected_type` values, HTTP errors, `Content-Type`) against
  `src/jobsboard/agents/`, `api.py` and `documents.py`.
- §5 data against migrations `0007` to `0020`. Every foreign key to `applications` and
  `documents` is `ON DELETE CASCADE`.
- §6 rules against the agents: Sweeper's deletes (`agents/erasure.py`) and the document
  workflow (`orchestrator/document_workflow.py`).
- §9 acceptance-test names and whether each test still has a skip. The evaluation scripts
  named in §9 were checked for in `eval/`.
- Status lines and owners.

## Findings and decisions

| # | Doc | Finding | Decision |
| --- | --- | --- | --- |
| 1 | AG-1 §4 | `detected_type` was missing `jpeg` and `png` (added by S-14) | Fixed |
| 2 | S-8 §5 | Same, in the `documents` table (migration `0017`) | Fixed |
| 3 | S-8 §4 | 409 `application_closed` named Rejected only. Withdrawn is also closed (S-10 R8) | Fixed |
| 4 | S-8 §4 | Download `Content-Type` was missing `image/jpeg` and `image/png` | Fixed |
| 5 | S-8 D5 | `DOCUMENT_WORKFLOW` was listed as its first three steps. It now has seven | Fixed: the code's list is current; the doc gives the list as of 2026-12-05 |
| 6 | AG-2, S-8, S-9 §9 | Tests were still described as "skipped until built" | Fixed: "passing since" the build date |
| 7 | AG-2 §4 | Pillow (S-14) was missing from "Built on" | Fixed |
| 8 | AG-1 R4 | R4 claimed a contract test that no other module opens `quarantine/`. That test was never written | Fixed: the doc now says the rule is enforced by convention only (a known gap) |
| 9 | AG-2, AG-3, S-8 §9 | `eval/scan_check.py`, `eval/extraction_accuracy.py` and `eval/upload_reliability.py` were planned but not built | Recorded as not built. The "100 of 100 uploads" measure was never run |
| 10 | S-9 R3, AG-9 §5 | Notification runs (S-5, AG-8) are not deleted by erasure. They hold only an event id and a recipient count | Docs fixed to say so, and the question raised as S-9 OQ-4 for the team (Aditya owns AG-9) |
| 11 | AG-9 | The owner changed to Aditya | Noted only; no change |

## Open

- S-9 OQ-4: either accept that notification runs remain after erasure, or have Sweeper delete
  them. AC-34 does not check them.
- The evaluation scripts in finding 9 remain unbuilt.
