# Agent design doc AG-1: Porter (intake)

**Stories:** S-8 (upload), S-15 (no unscanned file reaches anyone). **Owner:** Abraham. **LLM:** no.
**Status:** designed only. Contract: `docs/design/architecture.md` §4.1.

## 1. Problem
An upload must be stored exactly as sent (proposal upload-reliability measure, AC-14), but must not be readable by a person or a later stage until AG-2 has scanned it (A-10).

## 2. Scope
Check the upload's size and real type, store its bytes in `quarantine/`, and record its SHA-256 hash.

## 3. Non-goals
- No malware scan (AG-2), no text extraction (AG-3).
- No image formats above the cut line: JPEG and PNG are accepted only when S-14 is in.

## 4. Interface
`jobsboard.agents.intake.IntakeAgent`, `name = "intake"`.
- Input `IntakeInput`: `application_id: str`, `filename: str`, `declared_content_type: str`, `upload_key: str` (where the portal streamed the raw bytes).
- Output `StoredFile`: `document_id: str`, `storage_key: str` (under `quarantine/`), `sha256: str`, `size: int`, `detected_type: Literal["pdf", "docx"]`.

## 5. Data
Writes one `documents` row (`scan_status = "pending"`). `sha256` is lowercase hex of the exact bytes received.

## 6. Rules
- **R1.** `detected_type` comes from magic bytes (`%PDF-` for PDF; a ZIP with `[Content_Types].xml` and `word/document.xml` for DOCX), never from the filename or declared type.
- **R2.** `reject` with reason `"unsupported_type"` if R1 finds neither; `"too_large"` if `size > MAX_UPLOAD_MB`; `"empty"` if `size == 0`; `"encrypted_pdf"` if the PDF has an `/Encrypt` dictionary.
- **R3.** The stored bytes are byte-identical to the upload; the SHA-256 recorded equals the hash of what was received.
- **R4.** The file is written under `quarantine/` only. Nothing outside AG-2 may read `quarantine/`.
- **R5 (idempotent).** A second run with the same input finds the existing `documents` row by (application_id, sha256) and returns it.

## 7. Edge cases
- A PDF renamed `.docx`, or an EXE renamed `.pdf` (R1).
- A file exactly `MAX_UPLOAD_MB` (accepted) and one byte over (refused).
- The same file uploaded twice for one application (R5).

## 8. Decisions (D) and open questions (OQ)
- D1. `MAX_UPLOAD_MB` defaults to 10 (proposal) and is a setting.
- D2. Refusals are `reject`, never `retry`: they will not succeed on a second try.
- OQ-1 (Q-14). Who is told about a refused file? Do not build anything that depends on this. Stop and ask.

## 9. Acceptance tests
Contract tests `tests/agents/test_ag1_intake.py` (not yet written): one per R2 reason, byte identity (R3), idempotency (R5). Supports AC-14 and the upload-reliability script.
