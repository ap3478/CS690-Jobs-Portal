# Gap check reply: S-8

Reply of a fresh Claude Code subagent (Claude Opus 5.5), 2026-11-15, given only `prompts/gap_check_prompt.md` and the full text of `S-8.md` as it stood before this check, and told not to read any other file. Recorded verbatim. Verdicts are in `S-8-gap-adjudication.md`.

---

Questions I would have to guess the answer to in order to build S-8 (not answered):

**Scope of this task**
1. Which single acceptance criterion is this task for (AC-14, or AC-21 to AC-23), and which files may I change?
2. The AC-14 test is "not yet written". Who writes it, and should I wait for it? I may not write it myself because `tests/` is off-limits.
3. What do AC-21, AC-22 and AC-23 check exactly? Both AC-14 and AC-23 are cited for R2. How do they differ?
4. Is `eval/upload_reliability.py` part of the check for this task? Does it exist yet? Where do the 100 files come from, and how does it simulate a restart?
5. May I add dependencies? FastAPI multipart needs `python-multipart`, and PDF/DOCX text extraction and scanning need libraries.

**Auth and roles**
6. How are "applicant" and "recruiter" identified in a request (header, token, test fixture)?
7. What status code and body come back for the wrong role, or for no identity: 401 or 403?
8. Can an applicant upload only to their own application? What happens when they upload to someone else's?
9. Who may call `GET /applications/{id}/documents`: the applicant, the recruiter, or both? Do they see the same fields?
10. Can any recruiter download, or only the one on that job or application? This is separate from the jurisdiction question in OQ-2.
11. Can applicants download or delete their own documents?

**POST upload**
12. What is the multipart field name for the file?
13. What happens if the application does not exist (404?), or is withdrawn, closed or past some stage?
14. Must the application already exist (S-7), or can the resume be sent with the apply request?
15. What format is `document_id` (UUID, int)? Should the 202 include a `Location` header?
16. Are the AG-1 R1 to R2 checks done synchronously, so POST returns an error, or asynchronously, so POST returns 202 and the document is later "refused"?
17. If synchronous, which status codes (413, 415, 422) and which JSON body for each failure?
18. What exactly are AG-1 R1 to R2? This doc does not say. For example:
    - Is the type checked by extension, by declared Content-Type, by magic bytes, or by all three?
    - What happens on a mismatch?
    - Are .doc, .docm, .dotx or macro-enabled files accepted?
    - What counts as "encrypted" for a PDF (user password only, or owner/permissions password too) and for a DOCX?
    - Are empty (0-byte) files accepted?
19. Is 10 MB 10×1024×1024 or 10,000,000 bytes? Is the limit inclusive? What is the setting's name and source (env var, config file)?
20. How should filenames be handled: sanitised or stored verbatim, Unicode, path characters, very long names?
21. Is the same bytes uploaded twice (same SHA-256) deduplicated or kept as a new document?
22. Is there a maximum number of documents per application?
23. When there are several documents, which one is "the resume" (for the recruiter view and the S-4 fit score)?

**Statuses and reasons**
24. What are all the values of `scan_status` (pending, clean, refused, error, ...)?
25. How does the 202 `status: "processing"` relate to `scan_status`? Is there a separate overall or extraction status?
26. What are all the possible `refused_reason` values and their exact strings (type, size, encryption, scan)?
27. Is "file refused: failed security scan" the value of `refused_reason`, or display text built from it?
28. What is `refused_reason` when the file is not refused: null, absent or ""?
29. What status results if the scanner times out, errors or is unavailable? Is it retried?
30. If extraction (AG-3) fails, does that change any status or block download?

**GET list and download**
31. What order is the list returned in? Are refused documents shown to recruiters? (This ties to OQ-1.)
32. Is `size` in bytes? Is `sha256` lowercase hex?
33. What is the 404 body for "not clean" versus "erased" versus "no such document"? Should erased return 410 instead?
34. Which download headers are needed: Content-Type (stored or detected), and `Content-Disposition` with the original filename?
35. What is "erasure"? Which story defines it, who triggers it, and what is deleted (bytes, row, extracted text)?

**Agent workflow (architecture.md is not given)**
36. What are the interfaces of AG-1, AG-2 and AG-3?
37. How do they run: in-process, a FastAPI background task, or a queue/worker?
38. In tests, does the workflow run synchronously so that TestClient sees the final state?
39. Is the order strictly AG-1 → AG-2 → AG-3? Does extraction count as "opening" the file, so that it must wait until the file is clean?
40. Which scanner does AG-2 use (ClamAV, a stub, an external service)? How is it faked in tests (EICAR file?)?
41. Which extraction library is used? Where is the extracted text stored (a column on `documents`, another table)? What format is it in?
42. How is "resume from its last step" after a restart done? Where are step checkpoints kept? Are steps idempotent? What happens to a POST that is in flight when the server dies?

**Data and storage**
43. What columns does the `documents` row have (architecture §5 is not in this doc)?
44. What database or persistence does the project use? Byte-identical bytes after a restart need durable storage; is the current store in-memory?
45. Is storage the local filesystem or an object store? What is the root path setting? How are keys named under `quarantine/` and `clean/`?
46. When a file passes, is it moved or copied from `quarantine/` to `clean/`? Is the quarantine copy deleted?
47. What happens to the bytes of refused files: kept, deleted, and for how long?
48. When is the SHA-256 computed: on receipt, before quarantine? Is it checked again on download?

**Open questions the doc says to stop and ask (must not guess)**
49. OQ-1 (Q-14): Is the recruiter told about a refused file? If so, how?
50. OQ-2 (Q-12): May a recruiter outside the candidate's jurisdiction download the original before Interview? Related:
    - How is jurisdiction defined for recruiters and candidates?
    - What do the application stages look like, and what counts as "before Interview"?
    - What response does a blocked recruiter get (403 or 404)?
