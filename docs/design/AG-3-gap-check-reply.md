# Gap check reply: AG-3 (Scribe)

Reply of a fresh Claude Code subagent (Claude Opus 5.5), 2026-11-15, given only `prompts/gap_check_prompt.md` and the full text of `AG-3.md` as it stood before this check, and told not to read any other file. Recorded verbatim. Verdicts are in `AG-3-gap-adjudication.md`.

---

These are the questions I would have to guess the answer to when building AG-3 from this doc alone. I have not answered them.

**Interface and contract**
1. What method does the agent expose: `run()`, `process()`, `__call__`? Is it sync or async? Does it inherit a base class? The doc points to architecture.md §4.1 but doesn't restate the contract.
2. How are `needs_review` (R2) and `retry` (R3) returned? `ExtractedText` has no status or reason field. Is it a wrapper result, an exception, or a separate status type?
3. Which fields does `ScanResult` contain: file path, document_id, MIME type, scan verdict? Where does `document_id` come from?
4. What happens if the `ScanResult` verdict is not clean? Is it an error, `needs_review`, or can that never happen?
5. How is R1 enforced? Where is the `clean/` root configured? What do I return if the path resolves into `quarantine/` or outside `clean/`? What if the file is missing?
6. Is `name = "extraction"` a class attribute? Does `jobsboard.agents` already exist?

**File types and failures**
7. How do I tell PDF from DOCX: extension, the MIME type in `ScanResult`, or magic bytes? What happens with .doc, .rtf, .odt, .txt or images? Which outcome and which reason string?
8. What happens with an encrypted or password-protected PDF, a corrupt PDF or DOCX, or a library exception? Is each one `needs_review`, `retry`, or a domain exception? What reason strings and exception class names should I use?
9. Is there a time or memory limit for non-OCR extraction of pathological PDFs?

**R2 and "empty"**
10. Does "empty" mean exactly zero characters after trimming? Or should near-empty count too, such as only page numbers or a stray character from a scanned PDF's partial text layer?
11. What are the other valid `needs_review` reason values, if any besides `"no_text"`?

**R4 normalization**
12. Does "runs of whitespace collapsed" include newlines? Is everything collapsed to a single space, or are line and paragraph breaks kept, for example `\n+` becoming `\n`? This matters for AG-4 redaction and for skill extraction.
13. Is the output text trimmed at both ends? R2 trims, but R4 says nothing else changes.
14. What counts as whitespace: Python `str.isspace`, regex `\s`, or ASCII only? What about non-breaking space, zero-width characters, soft hyphens, control characters and NUL?
15. NFC keeps ligatures such as "ﬁ" that PDFs often emit. Should I leave them, or is NFKC acceptable? (R4 says NFC only.)
16. Should words hyphenated across line breaks in PDFs be rejoined? I assume not, under "nothing else is changed".

**PDF specifics**
17. Should pypdf extraction use plain mode or layout mode? Which pypdf version?
18. What separator goes between pages?
19. Is `pages` the total page count, or only pages that yielded text?
20. Headers and footers repeat on every page of a 30-page PDF. Should they stay duplicated (D1)?

**DOCX specifics**
21. How is `pages` computed for DOCX, which has no reliable page count? Options are `docProps/app.xml` Pages, counting explicit page breaks, or a fixed 1 or 0.
22. python-docx does not return headers and footers with the body. Which ones should be included (default, first-page, even-page, every section)? Where do they go in the output (before or after the body)? Should duplicates be removed?
23. Table cells: what order and separator? Should nested tables be included? Should merged cells that repeat be de-duplicated?
24. Should I include footnotes, endnotes, comments, tracked insertions and deletions, hyperlink text, and field results?
25. Text boxes are listed as a "known gap". Must they be excluded, or is including them acceptable? Will a test assert their absence?
26. How should text from tables be ordered relative to body paragraphs: document order or appended at the end?

**OCR, R3 and S-14**
27. Is OCR in scope for this build, or should I only keep `"ocr"` in the Literal and add an adapter stub?
28. What is the OCR flag's name and where does it come from (env var, settings, constructor argument)?
29. What is the Tesseract adapter's interface, timeout value, retry count and backoff? How is `retry` returned?
30. With OCR on, what happens if OCR also returns empty text?
31. For mixed PDFs (some pages have text, some are scanned), should only the image pages be OCR'd? What is `method` for a mixed result?

**Data and persistence**
32. Does the agent write `documents.extracted_text` and `extraction_method` itself, or return output for an orchestrator to save? Which repository or DB layer should it use?
33. Do these columns exist yet? Is a migration needed? Is `pages` stored?
34. Does the cascade delete with the application already exist, or must I add it?
35. What, if anything, is written on `needs_review` or `retry`?
36. Does R5 mean only deterministic output? Or should a document that has already been extracted be skipped or returned from cache, overwritten, or left alone?
37. Logging: should extracted text be kept out of logs and errors because it is personal data?

**Language (A-6)**
38. Should non-English text be detected and flagged, or passed through unchanged?

**Dependencies and tests**
39. Are `pypdf` and `python-docx` (and `pytesseract`) already in requirements.txt? If not, adding them needs approval.
40. Who writes `tests/agents/test_ag3_extraction.py` and the fixture resumes? `tests/` is team-owned and tests come before code. What content do the fixtures have, and what are the expected outputs?
41. Which acceptance criterion covers S-8? Only AC-20 (S-14) is named. Which check, when it passes, means the task is done?
42. Is `eval/extraction_accuracy.py` part of this task? Is there a recall target?
43. Section 8 says "No open questions". Is that still true, given the gaps above?
