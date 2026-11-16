# Gap check reply: AG-2 (Sentinel)

Reply of a fresh Claude Code subagent (Claude Opus 5.5), 2026-11-15, given only `prompts/gap_check_prompt.md` and the full text of `AG-2.md` as it stood before this check, and told not to read any other file. Recorded verbatim. Verdicts are in `AG-2-gap-adjudication.md`.

---

Questions I would have to guess the answers to while building AG-2 (Sentinel), grouped by area. I have not answered any of them.

**Contract and interface**
1. What is the agent base class and run method signature in `architecture.md` §4.1? What does the result envelope look like for `ok`, `reject` and `retry`?
2. Which fields does `StoredFile` have: `document_id`, `storage_key`, original filename, declared MIME type, size, hash?
3. On `reject`, is a `ScanResult` returned at all? If it is, what are `clean`, `storage_key` and `engine_version` set to?
4. Where does the reject `reason` go (envelope or result)? Should the ClamAV signature name or the matched PDF/DOCX marker be returned or stored alongside it?
5. What is the `stream` type passed to `Scanner.scan`: bytes, a binary file object, or an iterator of chunks?
6. What exactly is `engine_version`: the clamd version only, or version plus signature database version and date? If D2 cuts ClamAV, what is recorded?
7. Which module holds the domain error classes for this agent, and does any of them reach the HTTP API? If so, with which status codes?

**Order of checks and conflicting outcomes**
8. Does ClamAV run first or do the structural checks? If a file matches R1 and R2, or R2 and R3, which reason wins?
9. R4 says R2 and R3 "still ran". If a structural check fails while the scanner is unreachable, is the result `reject` (with that reason) or `retry`?
10. What counts as "cannot be reached": connection refused, timeout, a clamd error response, a stream-size-limit error? What timeout value should I use?
11. When the orchestrator's last attempt fails (AC-31), what `scan_status` does the document get? Neither `clean` nor `refused` covers it. Who writes it, the agent or the orchestrator?
12. How many retries and what backoff? Is that already defined in the orchestrator?

**File types and detection**
13. Which file types are allowed at all? Only PDF and DOCX? What happens to `.doc`, `.txt`, images or anything else: pass, reject, and with what reason?
14. Is the type decided by extension, by the MIME type from AG-1, or by magic bytes / content inspection?
15. Should the `.docm`-renamed-`.docx` case be caught by `[Content_Types].xml` (macroEnabled content type), by `vbaProject.bin`, or both?
16. A file that is corrupt or unparseable (an invalid zip, a broken PDF): reject with which reason, or pass to ClamAV only?
17. Password-protected or encrypted DOCX (an OLE CFB container, not a zip) and encrypted PDFs: refuse or accept?
18. Must the structural check cope with the EICAR-in-`resume.pdf` case (not a real PDF) without crashing before R1 applies?

**R2 details (DOCX)**
19. Does "any `*.bin` OLE part" mean any zip entry ending in `.bin`? Legitimate DOCX files often contain `word/printerSettings/*.bin` and `word/embeddings/oleObject*.bin`. Are those refused too?
20. Should OLE parts be found by filename or by the OLE magic header? What about ActiveX parts (`activeX*.bin`/`.xml`), `altChunk` or external relationships (remote template injection)?

**R2 details (PDF)**
21. What counts as "`/OpenAction` with a script"? Is `/OpenAction` with only `/GoTo` allowed? What about `/AA` (additional actions)?
22. Does `/EmbeddedFile` also cover the `/EmbeddedFiles` name tree and `/FileAttachment` annotations?
23. Are `/RichMedia`, `/XFA`, `/SubmitForm`, `/URI` and `/Launch` without a target in or out of scope?
24. Must hex-escaped names (e.g. `/J#61vaScript`) be normalised?
25. Must compressed object streams and filtered streams be decompressed to find name objects, or is a raw byte scan enough?
26. How do I tell a name object from a literal string such as `(/JavaScript)` in uncompressed text so the "mentions JavaScript" edge case passes? Is a PDF parsing library allowed, and which one (`requirements.txt` needs approval)?

**R3 (zip bomb)**
27. Is 100 MB 100×10^6 or 100×2^20 bytes? Does "over" mean strictly greater?
28. Is the ratio based on the sum of compressed sizes in the central directory, or on the file size on disk?
29. Can I trust the declared sizes in the zip headers, or must I actually stream-decompress with a cap?
30. Should nested zips, entry-count limits or stored (uncompressed, size-0) entries be handled?
31. Does R3, or something like it, apply to PDF Flate streams?

**Storage and data (R5, R6, §5)**
32. What is the storage adapter API for moving a file? Is the new key the old key with `quarantine/` swapped for `clean/`?
33. Is the move copy-then-delete? What happens if it fails halfway (file in both places, or DB updated but file not moved)?
34. Do the `documents.scan_status`, `scan_engine_version` and `storage_key` columns already exist, or do I add a migration? What is the initial or pending value?
35. Who writes to the `documents` table: this agent directly, or the orchestrator from the returned result? Through which data-access layer?
36. On `reject`, do I record `scan_engine_version` and the reason or signature in the database?
37. Does the retention job that deletes refused files exist? Is it in scope, and what is the retention period?
38. R6: if `scan_status` is already `refused`, do I re-scan or return the stored reject? How is the "stored result" rebuilt (from DB columns alone)?
39. R6: if the status is `clean` but the file is missing from `clean/`, what should happen?
40. What happens if two runs scan the same document at once (locking)?
41. AC-23 says "hash_kept". What hash, where is it stored, who computes it, and must the agent check it after the move? The hash is not in the interface.

**ClamAV deployment (D1, D2)**
42. Does the `clamd` sidecar Docker/compose config exist, or do I create it?
43. What host, port or socket do I use, and what env var or config names?
44. Should I add the CI service config? How are signatures refreshed or cached (`freshclam` in the image)?
45. clamd's stream size limit (StreamMaxLength): what is the maximum file size, and is that already enforced by AG-1?
46. Is D2 in effect now: do I build the ClamAV call or not? If it is cut, what happens to R1 and AC-21?

**Tests and eval**
47. `tests/test_s15_security_scan.py` and `tests/agents/test_ag2_security_scan.py` are "not yet written", and `tests/` is team-owned. Who writes them, and what do they assert exactly?
48. How does the fake `Scanner` decide something is infected (e.g. EICAR substring match)? Where does it live?
49. Where do the test fixtures come from: an EICAR file (which local or CI antivirus may quarantine), a macro DOCX, a JavaScript PDF, and the 20 clean files? Are they generated at test time or committed?
50. For `eval/scan_check.py`: real clamd or the fake? What output format and pass/fail criteria? Is it part of CI?

**Scope and process**
51. The status says "designed only; new scope". Is building approved? Which acceptance criterion is the first bounded task, and which files may I change?
52. OQ-1 (Q-14): should the reject output carry any field that a future notification would need, or nothing at all?
53. What may be logged (the filename may contain applicant PII; the signature name)?
