# Agent design doc AG-2: Sentinel (security scan)

**Story:** S-15. **Owner:** Abraham. **LLM:** no.
**Status:** built 2026-11-15 (R1 to R8; AC-21 to AC-23 pass); R5d (images) built 2026-11-16 for S-14 (gap-checked: `AG-2-images-gap-check-reply.md`, `AG-2-images-gap-adjudication.md`); new scope (`docs/proposal_followup.md`). Gap-checked 2026-11-15: `AG-2-gap-check-reply.md`, `AG-2-gap-adjudication.md`. Contract: `docs/design/architecture.md` §4.1.

## 1. Problem
Recruiters open applicants' files on company machines. A file with malware, macros or PDF scripts must be refused before any person or later stage reads it (A-10).

## 2. Scope
Decide whether a quarantined file may be used: scan it with ClamAV first, then check its type and structure; move a clean file to `clean/`; refuse and delete anything else.

## 3. Non-goals
- No sandbox detonation or cloud scanning: no file leaves the system.
- No repair or stripping of macros: a risky file is refused, not cleaned.
- No retention job: refused bytes are deleted at once (R6). No notification (OQ-1).

## 4. Interface
**Built on:** the agent contract (`jobsboard.agents.base`; see AG-1 §4); `ctx.storage` (`LocalDiskStorage`, `open` returns a binary file object, `move` is an atomic rename); `ctx.scanner` (`jobsboard.adapters.clamav.Scanner`: `scan(stream: BinaryIO) -> ScanVerdict{infected, signature, engine_version}`, raising `ScannerUnavailable`; `ClamdScanner` talks to the `clamd` container at `CLAMD_HOST`:`CLAMD_PORT` with `CLAMD_TIMEOUT_SECONDS` = 30, all in `compose.yaml` and CI already). `pypdf` and Pillow (added with S-14, D5 there) are in `requirements.txt`. Retries: the Conductor's 3 attempts with waits of 10 s and 60 s (`architecture.md` R2).

`jobsboard.agents.security_scan.SecurityScanAgent`, `name = "security_scan"`.
- Input: AG-1's `StoredFile` (`document_id`, `application_id`, `storage_key`, `sha256`, `size`, `detected_type`).
- Output `ScanResult` on `ok` only: `document_id`, `application_id`, `storage_key` (`clean/{application_id}/{document_id}`), `sha256`, `detected_type` (`"pdf"`, `"docx"`, `"jpeg"` or `"png"`; images since S-14), `engine_version`. On `reject` there is no output; `reason` holds the code (S-8 D7).
- Writes only its own columns through `jobsboard.db.documents`.

## 5. Data
Writes `scan_status` (`"clean"` or `"refused"`), `refused_reason`, `scan_signature` (ClamAV's threat name, when found), `scan_engine_version` (whenever ClamAV answered), `scanned_at`, `storage_key`. Never stores file contents in the database. If the run fails (scanner down after the last attempt), `scan_status` stays `"quarantined"` and S-8 shows `status = "failed"` (S-8 D6).

## 6. Rules
Checked in this order; the first that applies decides:
- **R1 (malware).** ClamAV scans the file. A signature → `reject`, `"malware"` (AC-21). `ScannerUnavailable` (refused connection, timeout, a clamd error or size-limit reply) → `retry`; nothing else is decided until a scan succeeds. `engine_version` is ClamAV's full version string (engine and signature database).
- **R2 (type).** `detected_type` `"unknown"` → `reject`, `"unsupported_type"`.
- **R3 (encrypted).** `"ole"` (password-protected Office file or old `.doc`), or a PDF whose `pypdf` reader reports `is_encrypted` → `reject`, `"encrypted"`.
- **R4 (damaged).** A PDF that `pypdf` cannot open, or a DOCX that is not a valid ZIP → `reject`, `"corrupt"`.
- **R5a (zip bomb, DOCX).** Decompress every entry with a running cap, never trusting the sizes in the ZIP headers: over 100 MiB in total, or a total over 100 × the file's size on disk, or more than 10,000 entries → `reject`, `"zip_bomb"`. Nested archives are not opened (embedded objects are refused by R5b).
- **R5b (active content, DOCX; D3).** `reject`, `"active_content"` when the package has: a macro-enabled or template main content type in `[Content_Types].xml` (catches a renamed `.docm`); any part named `vbaProject.bin`; any part under `word/activeX/`; any part under `word/embeddings/` (embedded OLE objects); an `altChunk` (`aFChunk`) relationship; or an external (`TargetMode="External"`) relationship of type `attachedTemplate`, `oleObject` or `subDocument`. `word/printerSettings/*.bin` and external hyperlinks are allowed.
- **R5c (active content, PDF; D3).** Parsed with `pypdf`, which decodes compressed object streams and hex-escaped names: `reject`, `"active_content"` when the catalog's name tree has `/JavaScript` or `/EmbeddedFiles`; an `/OpenAction` or any `/AA` (catalog, page or annotation) holds an action with `/S` of `/JavaScript` or `/Launch`; any annotation is `/FileAttachment`, `/RichMedia` or has such an action; or the form has `/XFA`. `/GoTo`, `/URI` and `/SubmitForm` are allowed. The word "JavaScript" in the page text is not an action and passes.
- **R5d (images; S-14 R2, D3).** For `"jpeg"` and `"png"`, after R1 and R2 and in this order; the first that applies decides:
  - Open with Pillow (`Image.open`, which reads only the header). If it raises, or `img.format` is not `"JPEG"`/`"MPO"` for `"jpeg"` or `"PNG"` for `"png"`: `reject`, `"corrupt"`.
  - Width × height from the header strictly over 40,000,000 (the same number as S-14 D3), or a zero dimension: `reject`, `"image_too_large"` (zero: `"corrupt"`). Nothing is decoded before this check.
  - A PNG with more than one frame (`n_frames > 1`, animated PNG): `reject`, `"unsupported_type"`. A JPEG/MPO with several frames passes; Scribe uses the first.
  - Decode every pixel of the first frame (`img.load()`, with `ImageFile.LOAD_TRUNCATED_IMAGES` left False): any exception, including a truncated file or Pillow's `DecompressionBombError`/`DecompressionBombWarning` (raised as errors inside this check only, with `warnings.catch_warnings`), is `reject`, `"corrupt"`.
  - Modes (CMYK, 16-bit, palette, transparency) and metadata (EXIF, ICC, text chunks) are allowed and left as they are; the file is never rewritten. `Image.MAX_IMAGE_PIXELS` is set to 40,000,000 once in `jobsboard.images`, which both Sentinel and Scribe import.
- **R6 (refusal).** On `reject` the file is deleted from `quarantine/` at once; the row keeps size, hash, reason and signature.
- **R7 (clean).** On `ok` the file is moved to `clean/`, then re-hashed: a SHA-256 different from `StoredFile.sha256` is `retry` (storage trouble). Then the row is updated (AC-23).
- **R8 (idempotent).** Keyed by `document_id`: `"clean"` → return the stored `ScanResult` without re-scanning (if the file is missing from `clean/`, `retry`); `"refused"` → `reject` with the stored reason; file already in `clean/` but row still `"quarantined"` (a crash after the move) → finish R7. The Conductor runs one step of a run at a time, so no extra locking.

## 7. Edge cases
- The EICAR test string in a file named `resume.pdf` (R1, AC-21: "file refused: failed security scan").
- A `.docm` renamed `.docx` (R5b, content type and `vbaProject.bin`).
- A PDF whose text says "JavaScript" (passes); a PDF with `/OpenAction` `/GoTo` (passes).
- A DOCX with printer settings (passes); with an embedded spreadsheet (refused, R5b).
- ClamAV down for all three attempts: the run fails, the file stays in `quarantine/` (AC-31).
- ClamAV signatures out of date: `engine_version` records what was used.

## 8. Decisions (D) and open questions (OQ)
- D1. ClamAV runs as the `clamd` Docker service with cached signatures (`compose.yaml`; the CI test job uses the same image). clamd's default stream limit is far above the 10 MiB upload cap.
- D2. If time runs short, the ClamAV call is cut and R2 to R5 stay (backlog §4e); `engine_version` is then `"structural-only"`. Not in effect.
- D3 (2026-11-15). Malware is checked before anything else so every file is scanned first (AG-1 D3). The DOCX active-content list in R5b was decided by Aditya Pothuri on 2026-11-15 (macros, ActiveX, embedded OLE objects, external templates; printer settings allowed).
- D4. PDF streams are decompressed by `pypdf` within its own built-in limits; a stricter cap for PDF bombs is a known gap.
- D5. Only the document id, reason code and ClamAV signature name are logged; never the filename or contents.
- OQ-1 (Q-14). Who is told about a refused file (applicant only, or recruiter too)? The reject carries only `reason`. Do not build anything that depends on this. Stop and ask.

## 9. Acceptance tests
`tests/test_s15_security_scan.py`, written before the code and skipped until built; passing since the build on 2026-11-15: AC-21 `test_ac21_eicar_refused`, AC-22 `test_ac22_macro_docx_refused`, AC-23 `test_ac23_clean_docx_accepted_and_hash_kept`. Test files are made at test time (the EICAR string as a constant, DOCX files with `zipfile`), never committed. In tests the scanner is a fake that reports the EICAR string as infected; the live ClamAV test is in `tests/test_adapters.py`. Contract tests `tests/agents/test_ag2_security_scan.py` are written by the build task before its code. `eval/scan_check.py` (real clamd, EICAR, a macro DOCX, a JavaScript PDF, 20 clean files; pass = all bad refused, all clean accepted) was planned for Phase 3 and **was not built**: the live ClamAV check is only `tests/test_adapters.py`'s EICAR test (a known gap, recorded 2026-12-05).
