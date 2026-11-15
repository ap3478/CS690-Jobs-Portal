# Agent design doc AG-2: Sentinel (security scan)

**Story:** S-15. **Owner:** Abraham. **LLM:** no.
**Status:** designed only; new scope (`docs/proposal_followup.md`). Contract: `docs/design/architecture.md` §4.1.

## 1. Problem
Recruiters open applicants' files on company machines. A file with malware, macros or PDF scripts must be refused before any person or later stage reads it (A-10).

## 2. Scope
Scan a quarantined file with ClamAV and structural checks; move a clean file to `clean/`; refuse anything else.

## 3. Non-goals
- No sandbox detonation or cloud scanning: no file leaves the system.
- No repair or stripping of macros: a risky file is refused, not cleaned.

## 4. Interface
`jobsboard.agents.security_scan.SecurityScanAgent`, `name = "security_scan"`.
- Input: `StoredFile` (from AG-1).
- Output `ScanResult`: `document_id: str`, `clean: bool` (always true on `ok`), `engine_version: str`, `storage_key: str` (now under `clean/`).
- Adapter `Scanner` (`jobsboard.adapters.clamav`): `scan(stream) -> ScanVerdict{infected: bool, signature: str | None, engine_version: str}`; faked in tests.

## 5. Data
Updates `documents.scan_status` (`clean` or `refused`), `scan_engine_version`, `storage_key`. Never stores file contents in the database.

## 6. Rules
- **R1.** `reject`, reason `"malware"`, when ClamAV reports a signature (AC-21).
- **R2.** `reject`, reason `"active_content"`, for a DOCX containing `word/vbaProject.bin` or any `*.bin` OLE part, or a PDF with `/JavaScript`, `/JS`, `/Launch`, `/EmbeddedFile` or `/OpenAction` with a script (AC-22).
- **R3.** `reject`, reason `"zip_bomb"`, when a DOCX's total uncompressed size is over 100 × its compressed size or over 100 MB.
- **R4.** `retry` when the scanner cannot be reached. After the orchestrator's last attempt the run fails (AC-31); structural checks R2 and R3 still ran.
- **R5.** On `ok`, the file moves from `quarantine/` to `clean/` and the scan is recorded with `engine_version` (AC-23). On `reject`, the file stays in `quarantine/` and is deleted by the retention job.
- **R6 (idempotent).** If `scan_status` is already `clean` for this document, return the stored result.

## 7. Edge cases
- The EICAR test string inside a file named `resume.pdf` (R1).
- A `.docm` renamed `.docx` (R2).
- A PDF that only mentions the word "JavaScript" in its text, not as a name object (must pass).
- ClamAV signatures out of date: the engine version is recorded so the report can say what was used.

## 8. Decisions (D) and open questions (OQ)
- D1. ClamAV runs as a `clamd` Docker sidecar with cached signatures; the CI service uses the same image.
- D2. If time runs short, the ClamAV call is cut and R2/R3 stay (backlog §4e).
- OQ-1 (Q-14). Who is told about a refused file (applicant only, or recruiter too)? Do not build anything that depends on this. Stop and ask.

## 9. Acceptance tests
`tests/test_s15_security_scan.py` (not yet written): AC-21 `test_ac21_eicar_refused`, AC-22 `test_ac22_macro_docx_refused`, AC-23 `test_ac23_clean_docx_accepted_and_hash_kept`. Contract tests in `tests/agents/test_ag2_security_scan.py`. `eval/scan_check.py` runs EICAR, a macro DOCX, a JavaScript PDF and 20 clean files.
