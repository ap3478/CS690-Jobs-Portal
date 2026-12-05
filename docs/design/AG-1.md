# Agent design doc AG-1: Porter (intake)

**Stories:** S-8 (upload), S-15 (no unscanned file reaches anyone). **Owner:** Abraham. **LLM:** no.
**Status:** built 2026-11-15 with S-8 task 1 (JPEG and PNG detection added 2026-11-16, S-14) (LEDGER entry 45); AC-14 and AC-21 to AC-23 pass; contract tests in `tests/agents/test_ag1_intake.py`. Gap-checked 2026-11-15: `AG-1-gap-check-reply.md`, `AG-1-gap-adjudication.md`. Contract: `docs/design/architecture.md` §4.1.

## 1. Problem
An upload must be stored exactly as sent (proposal upload-reliability measure, AC-14), but must not be readable by a person or a later stage until AG-2 has scanned it (A-10).

## 2. Scope
The first step of the document workflow: take the bytes the portal stored, confirm their size and hash, record what type they look like, and move them into `quarantine/`. Porter refuses only an empty file; everything else about the file is AG-2's decision, made after the malware scan (D3).

## 3. Non-goals
- No malware scan, no type, encryption or damage refusals (AG-2), no text extraction (AG-3).
- No size check beyond confirming the portal's (the portal refuses over 10 MiB, S-8 R1). JPEG and PNG are detected since S-14 (designed 2026-11-16); other images stay `"unknown"`.
- No notification about a refusal (OQ-1).

## 4. Interface
**Built on:** the agent contract in `jobsboard.agents.base` (`architecture.md` §4.1): a synchronous `run(input, ctx) -> AgentResult`, where `AgentResult.status` is `ok`, `retry`, `reject` or `needs_review` and `reason` carries the refusal code; agents never raise for an expected outcome. `ctx.storage` is `LocalDiskStorage`. The Conductor runs it as the first step of `DOCUMENT_WORKFLOW` (S-8 D5) and hands its output to AG-2; Porter starts nothing itself.

`jobsboard.agents.intake.IntakeAgent`, class attribute `name = "intake"`.
- Input `IntakeInput`: `document_id: str` (the run's subject; the Conductor builds it, D4).
- Output `StoredFile`: `document_id`, `application_id`, `storage_key` (`quarantine/{application_id}/{document_id}`), `sha256` (lowercase hex), `size` (bytes), `detected_type` (`"pdf"`, `"docx"`, `"ole"`, `"jpeg"`, `"png"` or `"unknown"`; the images since S-14, R1).
- Reads the `documents` row the portal wrote (S-8 §5); writes only its own columns through `jobsboard.db.documents`.

## 5. Data
Reads `application_id`, `upload_key`, `size`, `sha256`. Writes `detected_type`, `storage_key`, `scan_status` (`"quarantined"`, or `"refused"` with `refused_reason = "empty"`). `filename` and `declared_content_type` are never used to decide anything.

## 6. Rules
- **R1 (type, by content only).** `detected_type` is `"pdf"` when the bytes start with `%PDF-` at offset 0; `"docx"` when they are a ZIP (`zipfile.is_zipfile`) whose entry list holds exactly-named `[Content_Types].xml` and `word/document.xml`; `"ole"` when they start with the OLE compound-file signature `D0 CF 11 E0 A1 B1 1A E1` (password-protected Office files and old `.doc`); `"jpeg"` when they start with `FF D8 FF`; `"png"` when they start with the 8-byte PNG signature `89 50 4E 47 0D 0A 1A 0A` (S-14 R1); otherwise `"unknown"`. Porter reads only the first bytes and the ZIP's entry list, never the entries' contents (zip bombs are AG-2's, R3 there).
- **R2 (empty).** A 0-byte upload is `reject`, reason `"empty"`. Checked first.
- **R3 (byte identity).** Porter re-reads the upload and recomputes its SHA-256 and size. If they differ from the portal's values, the step returns `retry` (storage trouble), and after the Conductor's last attempt the run fails.
- **R4 (quarantine).** On `ok` the file is moved (`Storage.move`, an atomic rename) from `uploads/` to `quarantine/`, and only then is the row updated. Only AG-2 reads `quarantine/`. This is enforced by convention only: no automated test checks that no other module opens a `quarantine/` key (a known gap; until 2026-12-05 this rule claimed such a contract test, which was never written).
- **R5 (idempotent).** Keyed by `document_id`. If the row is already past `"received"`, Porter returns its stored outcome without touching storage: `ok` with the `StoredFile` for `quarantined` or `clean`, `reject` with the stored reason for `refused`. If the file is already in `quarantine/` but the row still says `"received"` (a crash between move and update), Porter finishes the update.
- **R6 (refused bytes).** On `reject`, the upload is deleted from storage at once; the row keeps size, hash and reason.
- **R7 (failures).** A missing upload file or a storage error is `retry` (then the run fails after the Conductor's last attempt, AC-31's pattern).

## 7. Edge cases
- A 0-byte file (R2). A PDF named `.docx`, an EXE named `.pdf`, the EICAR text named `resume.pdf` (all pass Porter with their real `detected_type`; AG-2 decides).
- The same bytes uploaded twice: two documents, two runs (S-8 D2).
- A crash after the move and before the row update (R5).

## 8. Decisions (D) and open questions (OQ)
- D1. `MAX_UPLOAD_MB` = 10 MiB (A-12), enforced by the portal's store.
- D2. Refusals are `reject`, never `retry`: they will not succeed on a second try.
- D3 (2026-11-15, gap check). Type, encryption and damage refusals moved to AG-2 and run after the malware scan, so every upload is scanned before any refusal is decided. AC-21's EICAR file named `resume.pdf` is otherwise refused as the wrong type and never reaches the scan.
- D4. Nothing is logged except the document id and the outcome (filenames can hold personal data).
- OQ-1 (Q-14). Who is told about a refused file? Do not build anything that depends on this. Stop and ask.

## 9. Acceptance tests
Contract tests `tests/agents/test_ag1_intake.py`, written by the build task before its code (approved in that task's plan): each `detected_type`, `"empty"`, byte identity and hash mismatch (R3), the move and R4, idempotency including the crash case (R5), deletion on reject (R6). Supports AC-14 and the upload-reliability script, which needs nothing extra from Porter.
