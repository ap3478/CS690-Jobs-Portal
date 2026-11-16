# Gap check adjudication: AG-1 (Porter)

Each question from `AG-1-gap-check-reply.md` is marked **Real gap** (then decided in `AG-1.md`) or **Answered**. Section references are to the revised `AG-1.md`. Adjudicated by Claude Code (Claude Opus 5.5) on 2026-11-15, for review by Aditya Pothuri.

**Design change.** Type, encryption and damage refusals moved from Porter to Sentinel (AG-1 D3, AG-2 D3) so that every upload is malware-scanned before any refusal. Without this, AC-21's EICAR file named `resume.pdf` is refused as the wrong type and never reaches the scan. This makes questions 6 and 10 to 18 mostly AG-2's; the answers below point there.

| # | Verdict | Resolution |
| --- | --- | --- |
| 1 | Real gap | §4 Built on: `AgentResult` with status and reason; no exception for expected outcomes. |
| 2 | Real gap | §4 Built on: `run(input, ctx)`, synchronous, `jobsboard.agents.base`. |
| 3 | Real gap | §4: the Conductor calls it; the HTTP errors are S-8's. |
| 4 | Real gap | §4: the Conductor hands the output to AG-2. |
| 5 | Real gap | R7: `retry`, then the run fails. |
| 6 | Real gap | R2 first; size is the portal's; the rest is AG-2's order (AG-2 §6). |
| 7 | Real gap | §3 and S-8 R1: the portal's store stops at the limit while streaming. |
| 8 | Real gap | D1: MiB (A-12). |
| 9 | Real gap | D1: `MAX_UPLOAD_MB` in `settings.py`, an integer. |
| 10 | Real gap | R1: offset 0 only. |
| 11 | Real gap | R1: must open as a ZIP; both entries, exact names. |
| 12 | Real gap | R1 gives them `"docx"`; AG-2 R5b refuses macro-enabled and template packages. |
| 13 | Real gap | R1: `"ole"`; AG-2 R3 refuses it as `"encrypted"`. |
| 14 | Real gap | AG-2 R4 (`"corrupt"`) and R5a (zip bomb); Porter never reads entry contents. |
| 15 | Real gap | §3: S-14 is out; images are `"unknown"`; no flag. |
| 16 | Real gap | §5: stored by the portal and shown; never used to decide. |
| 17 | Real gap | AG-2 R3: `pypdf`'s `is_encrypted` (already a dependency). |
| 18 | Real gap | AG-2 R3: `pypdf` reads the final trailer, not content streams or old revisions. |
| 19 | Real gap | §4 Built on: a `LocalDiskStorage` key, `uploads/{application_id}/{document_id}`. |
| 20 | Real gap | R4: the move removes it from `uploads/`; R6 deletes it on reject; nothing else reads `uploads/`. |
| 21 | Real gap | §4: `quarantine/{application_id}/{document_id}` under `JOBSBOARD_STORAGE_DIR`; no extension or filename in keys. |
| 22 | Real gap | R4: atomic rename first, then the row; R5 repairs a crash in between. |
| 23 | Real gap | R4: convention plus a contract test; Porter reads `uploads/`, not its own quarantine write. |
| 24 | Real gap | S-8 §5 (migration `0007`). |
| 25 | Real gap | S-8 §4: `uuid4().hex`, made by the portal. |
| 26 | Real gap | §5: the row records `refused` and the reason; the Conductor records the step. No notification (OQ-1). |
| 27 | Real gap | Not needed: the portal checks the application; the foreign key enforces it. |
| 28 | Real gap | R5: keyed by `document_id`; identical bytes are separate documents (S-8 D2). |
| 29 | Real gap | R5: return the stored outcome. |
| 30 | Real gap | R5 and R7: finish the update if the file is in quarantine; a missing file is `retry`. |
| 31 | Real gap | No unique constraint on (application_id, sha256); each upload is its own document and run. |
| 32 | Real gap | R5: the lookup by `document_id` comes first; no re-validation. |
| 33 | Real gap | R5: a refused document stays refused; a new upload is a new document. |
| 34 | Real gap | §9: the build task writes them before its code, in its approved plan. |
| 35 | Real gap | §9: nothing extra is needed from Porter. |
| 36 | Answered | §4 Built on restates the contract. |

Totals: 35 real gaps decided; 1 answered.
