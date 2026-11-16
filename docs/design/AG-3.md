# Agent design doc AG-3: Scribe (extraction)

**Stories:** S-8 (and S-14, stretch). **Owner:** Abraham. **LLM:** no.
**Status:** built 2026-11-15 with S-8 task 1 (LEDGER entry 45); AC-14 passes; contract tests in `tests/agents/test_ag3_extraction.py`; OCR (S-14) not built. Gap-checked 2026-11-15: `AG-3-gap-check-reply.md`, `AG-3-gap-adjudication.md`. Contract: `docs/design/architecture.md` §4.1.

## 1. Problem
Skill extraction needs the resume's text. PDF and DOCX resumes must give usable text without the applicant converting them (E-18).

## 2. Scope
Extract plain text from a clean PDF or DOCX, in reading order, with line breaks kept. OCR of scanned images is out (S-14 is below the cut line).

## 3. Non-goals
- No OCR, no Tesseract, no OCR flag: `method` is never `"ocr"` until S-14 is built.
- No layout analysis, no tables-to-structure, no translation or language detection (A-6: English only; other text passes through unchanged).
- No redaction (AG-4 does that). No de-hyphenation, no ligature changes.

## 4. Interface
**Built on:** the agent contract (`jobsboard.agents.base`; see AG-1 §4); `ctx.storage`; `pypdf` 6.21.4 and `python-docx` 1.2.0 (both in `requirements.txt`).

`jobsboard.agents.extraction.ExtractionAgent`, `name = "extraction"`.
- Input: AG-2's `ScanResult` (`document_id`, `application_id`, `storage_key` under `clean/`, `sha256`, `detected_type` `"pdf"` or `"docx"`, `engine_version`). AG-2 passes only clean files, so a non-clean input cannot happen.
- Output `ExtractedText`: `document_id`, `text`, `method` (`"pdf"` or `"docx"`), `pages`.
- Writes only its own columns through `jobsboard.db.documents`.

## 5. Data
Writes `extracted_text`, `extraction_method`, `pages`, `extracted_at` on `ok`; nothing on `needs_review` or a failure. The `documents` row (and so the text) is deleted with its application (`ON DELETE CASCADE`, S-8 §5). The text is personal data: it is never logged or put in an error message.

## 6. Rules
- **R1 (clean only).** The input's `storage_key` must start with `clean/`; anything else is a bug and raises (the Conductor counts it as a failed attempt). A missing file is `retry`.
- **R2 (no text).** `needs_review`, reason `"no_text"`, when the normalized text (R4) is empty. "Empty" means zero characters; a few stray characters still count as text.
- **R3 (damaged).** If `pypdf` or `python-docx` raises while reading, `reject`, reason `"corrupt"` (AG-2 normally catches damaged files first).
- **R4 (normalization).** In order: Unicode NFC; delete zero-width characters (U+200B to U+200D, U+FEFF) and soft hyphens (U+00AD); turn every other control character except `\n` into a space; in each line, turn every run of whitespace (`str.isspace`, including no-break space) into one space and strip the line; turn runs of two or more empty lines into one empty line; strip the whole text. Nothing else changes.
- **R5 (idempotent).** If `extracted_text` is already set for the document, return it without re-reading the file. The same file always gives the same text.
- **R6 (PDF).** `pypdf` plain mode (`extract_text()`), one page at a time, pages joined by an empty line. `pages` is the PDF's total page count. Repeated headers and footers are kept (D1).
- **R7 (DOCX).** In document order, body paragraphs and tables; a table's cells row by row, cells joined by `" | "` and rows by line breaks, a merged cell that python-docx repeats in a row taken once, nested tables included in place. Paragraph text is python-docx's `Paragraph.text` (which includes hyperlink text). Then headers before the body and footers after it: every section's default, first-page and even-page header and footer, each distinct text once. Not included: footnotes, endnotes, comments, text boxes (a known gap). `pages` is `docProps/app.xml`'s `<Pages>` when present, else 1.

## 7. Edge cases
- A scanned PDF with no text layer (R2: `needs_review`, `"no_text"`).
- A DOCX with tables, nested tables and merged cells (R7); with text boxes (not extracted).
- A 30-page PDF (no page limit; the upload is capped at 10 MiB).
- Text with ligatures (`ﬁ` stays), soft hyphens (removed), no-break spaces (become spaces).

## 8. Decisions (D) and open questions (OQ)
- D1. Headers and footers are kept; they rarely hold skills but removing them risks losing contact lines AG-4 must redact.
- D2 (2026-11-15, gap check). Line breaks are kept (R4) so AG-4 can redact by line and Scout's whole-word matching (S-4 R6) is unaffected.
- D3. OCR (S-14) is out of scope; when it is built it gets its own design and flag.
- No open questions.

## 9. Acceptance tests
Contract tests `tests/agents/test_ag3_extraction.py`, written by the build task before its code, with PDF and DOCX fixtures made at test time (`python-docx` for DOCX; a small hand-written PDF): R2, R3, each step of R4, R6 page joining and count, R7 order, tables, headers and footers, R5. AC-21 checks that a refused file is never extracted. `eval/extraction_accuracy.py` (skill recall downstream) is Phase 3 and has no target yet.
