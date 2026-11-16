# Gap check reply: AG-1 (Porter)

Reply of a fresh Claude Code subagent (Claude Opus 5.5), 2026-11-15, given only `prompts/gap_check_prompt.md` and the full text of `AG-1.md` as it stood before this check, and told not to read any other file. Recorded verbatim. Verdicts are in `AG-1-gap-adjudication.md`.

---

These are the questions I would have to guess at to build AG-1 from this doc alone. I have not answered any of them.

**Contract and framework**
1. What does "reject" look like in code: an exception class, a result envelope with a status and reason, or something else? The doc points to `architecture.md` §4.1 for the contract but doesn't restate it.
2. Is there a base agent class or protocol in `jobsboard.agents`? What is the entry method called, what is its signature, and is it sync or async?
3. Who calls `IntakeAgent`: an HTTP upload endpoint, an orchestrator, or something else? If an endpoint is in scope, what status codes and JSON bodies should each reject reason map to?
4. Does AG-1 hand off to AG-2 itself, or does something else trigger the scan?
5. If the input can't be read (missing `upload_key`, storage I/O error, database error), is that a `reject`, a `retry`, or an unhandled error? D2 only covers validation refusals.

**Check order and edge cases between rules**
6. What order are the R2 checks done in? A 0-byte file has no magic bytes, so is it `"empty"` or `"unsupported_type"`? An oversized EXE could be `"too_large"` or `"unsupported_type"`. An oversized encrypted PDF could be `"too_large"` or `"encrypted_pdf"`.
7. Is the size check done while streaming, so reading stops early, or after reading the whole file?
8. Does "MB" in `MAX_UPLOAD_MB` mean 10,000,000 bytes or 10 × 1,048,576 bytes? The "exactly MAX_UPLOAD_MB / one byte over" tests depend on this.
9. How is the setting supplied: an environment variable name, a settings module, or a constructor argument? Can it be fractional?

**Type detection (R1)**
10. Must `%PDF-` be at byte 0, or anywhere in the first 1024 bytes the way many PDF readers allow?
11. How strict is the DOCX check? Is the `PK\x03\x04` signature enough, or must the file open as a valid ZIP? Must both entries be present? Is the match exact and case-sensitive?
12. Should DOCM, DOTX and other files with the same ZIP layout be accepted as `"docx"`?
13. A password-protected DOCX is an OLE container, not a ZIP. Is that `"unsupported_type"` or a separate reason?
14. Should a corrupt or truncated ZIP or PDF be rejected, and with which reason? Is ZIP-bomb protection expected here, given that text extraction belongs to AG-3?
15. Is S-14 currently in or out, and how does the code find out (feature flag, setting)? If it's in, `detected_type`'s `Literal["pdf", "docx"]` has no JPEG or PNG values. What are they called, and what are their magic-byte rules?
16. Are `filename` and `declared_content_type` used at all? Are they stored, logged, or checked against the detected type, or only ignored?

**Encrypted PDF**
17. How is `/Encrypt` detected: a raw byte search, parsing the trailer, or a PDF library? A library would mean adding to `requirements.txt`, which needs approval.
18. How should false positives be handled, such as `/Encrypt` appearing in a content stream or only in an earlier incremental-update revision?

**Storage**
19. What is `upload_key`: a local path, an object-store key, or something else? How do I read it?
20. Who deletes the raw upload at `upload_key` afterwards? Can anyone else read it before the scan? If so, that would bypass A-10.
21. What storage backend and root is `quarantine/` relative to? What format should `storage_key` take (`quarantine/{document_id}`, include `application_id`, keep the extension or filename)?
22. Must the write be atomic (temp file then rename)? What cleanup is needed if the file write or the database insert fails partway? Which happens first, the row or the file?
23. How is "nothing outside AG-2 may read `quarantine/`" (R4) enforced: filesystem permissions, an access-checking storage wrapper, convention, or a test? Can AG-1 read back its own write to verify it?

**Data (`documents` row)**
24. Does the `documents` table exist yet? What database or storage layer does it use, and what is its full schema (filename, declared type, size, detected type, created_at, and so on)?
25. How is `document_id` generated: UUID4, derived from the hash, or something else?
26. Is a rejected upload recorded anywhere (a `documents` row, an audit log)? Or does recording it count as "depending on" OQ-1?
27. Should `application_id` be checked against an existing application? What happens if it is unknown?

**Idempotency (R5)**
28. Does "same input" mean the same bytes (same `application_id` and `sha256`) even when `filename` or `upload_key` differ? If the filename differs, which filename wins?
29. If the existing row is no longer `pending` (already scanned clean, infected, or failed), return it anyway or do something else?
30. If the row exists but its quarantine file is missing, what should happen?
31. Is there a unique constraint on (`application_id`, `sha256`)? How should two identical uploads arriving at the same time be handled?
32. Does validation run again on a repeat upload, or does the lookup come first? The hash still has to be computed before the lookup.
33. If the same bytes were rejected earlier, is the second attempt rejected again, or is the rejection remembered?

**Process and tests**
34. `tests/agents/test_ag1_intake.py` "is not yet written". Who writes it? AGENTS.md says tests come before code and that `tests/` must not be changed.
35. What exactly does the upload-reliability script for AC-14 measure, and does this agent need to expose anything for it (metrics, logs, counters)?
36. Is there anything in `architecture.md` §4.1 that adds to or overrides this doc, for example a shared agent result type or shared error codes?
