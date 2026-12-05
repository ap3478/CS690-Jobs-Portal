# Agent design doc AG-3: Scribe (extraction)

**Stories:** S-8 (and S-14, stretch). **Owner:** Abraham. **LLM:** no.
**Status:** built 2026-11-15 with S-8 task 1 (LEDGER entry 45); AC-14 passes; contract tests in `tests/agents/test_ag3_extraction.py`; OCR (S-14: R8 to R11) built 2026-11-16 (AC-20 passes in CI and Docker); gap-checked: `AG-3-ocr-gap-check-reply.md`, `AG-3-ocr-gap-adjudication.md`. Gap-checked 2026-11-15: `AG-3-gap-check-reply.md`, `AG-3-gap-adjudication.md`. Contract: `docs/design/architecture.md` §4.1.

## 1. Problem
Skill extraction needs the resume's text. PDF and DOCX resumes must give usable text without the applicant converting them (E-18).

## 2. Scope
Extract plain text from a clean PDF, DOCX, JPEG or PNG, in reading order, with line breaks kept; images and PDFs with no text layer by OCR (S-14, designed 2026-11-16).

## 3. Non-goals
- No image clean-up before OCR (S-14 §3); no languages other than English (A-6).
- No layout analysis, no tables-to-structure, no translation or language detection (A-6: English only; other text passes through unchanged).
- No redaction (AG-4 does that). No de-hyphenation, no ligature changes.

## 4. Interface
**Built on:** the agent contract (`jobsboard.agents.base`; see AG-1 §4); `ctx.storage`; `pypdf` 6.21.4 and `python-docx` 1.2.0 (both in `requirements.txt`); for OCR (S-14 D5) `pytesseract`, `pypdfium2` and Pillow, and the `tesseract` binary with English data.

`jobsboard.agents.extraction.ExtractionAgent`, `name = "extraction"`.
- Input: AG-2's `ScanResult` (`document_id`, `application_id`, `storage_key` under `clean/`, `sha256`, `detected_type` `"pdf"`, `"docx"`, `"jpeg"` or `"png"`, `engine_version`). AG-2 passes only clean files, so a non-clean input cannot happen.
- Output `ExtractedText`: `document_id`, `text`, `method` (`"pdf"`, `"docx"`, `"ocr"` for an image or `"pdf_ocr"` for a scanned PDF), `pages` (1 for an image).
- Writes only its own columns through `jobsboard.db.documents`.

## 5. Data
Writes `extracted_text`, `extraction_method`, `pages`, `extracted_at` on `ok`; nothing on `needs_review` or a failure. The `documents` row (and so the text) is deleted with its application (`ON DELETE CASCADE`, S-8 §5). The text is personal data: it is never logged or put in an error message.

## 6. Rules
- **R1 (clean only).** The input's `storage_key` must start with `clean/`; anything else is a bug and raises (the Conductor counts it as a failed attempt). A missing file is `retry`.
- **R2 (no text).** `needs_review`, reason `"no_text"`, when the normalized text (R4) is empty after R6 or R7, and after R9 for a PDF (so a scanned PDF is OCR'd first). "Empty" means zero characters; a few stray characters still count as text.
- **R3 (damaged).** If `pypdf`, `python-docx`, Pillow or `pypdfium2` raises while reading or rendering, `reject`, reason `"corrupt"` (AG-2 normally catches damaged files first). Tesseract errors are R10's.
- **R4 (normalization).** In order: Unicode NFC; delete zero-width characters (U+200B to U+200D, U+FEFF) and soft hyphens (U+00AD); turn every other control character except `\n` into a space; in each line, turn every run of whitespace (`str.isspace`, including no-break space) into one space and strip the line; turn runs of two or more empty lines into one empty line; strip the whole text. Nothing else changes.
- **R5 (idempotent).** If `extracted_text` is already set for the document, return it without re-reading the file. The same file always gives the same text.
- **R6 (PDF).** `pypdf` plain mode (`extract_text()`), one page at a time, pages joined by an empty line. `pages` is the PDF's total page count. Repeated headers and footers are kept (D1).
- **R7 (DOCX).** In document order, body paragraphs and tables; a table's cells row by row, cells joined by `" | "` and rows by line breaks, a merged cell that python-docx repeats in a row taken once, nested tables included in place. Paragraph text is python-docx's `Paragraph.text` (which includes hyperlink text). Then headers before the body and footers after it: every section's default, first-page and even-page header and footer, each distinct text once. Not included: footnotes, endnotes, comments, text boxes (a known gap). `pages` is `docProps/app.xml`'s `<Pages>` when present, else 1.

- **R8 (images; S-14 R3).** Open with Pillow (`jobsboard.images`, the same 40,000,000-pixel limit as AG-2 R5d) and take the first frame; apply `ImageOps.exif_transpose` (if the EXIF data is malformed and it raises, skip it and log); flatten any transparency (modes `RGBA`, `LA`, `P` with transparency) onto white; convert every other mode (CMYK, 16-bit, `1`, `L`, `P`) to RGB. These are format steps, not clean-up. Then `pytesseract.image_to_string(image, lang="eng", timeout=20)` with Tesseract's defaults (no `--psm`/`--oem` options, no orientation detection; the binary is found on `PATH`, `pytesseract.tesseract_cmd` is not set). R4 normalizes the text. `method` `"ocr"`, `pages` 1.
- **R9 (scanned PDFs; S-14 R3, D2, D4, D6).** OCR a PDF only when R6's whole text, after R4, is empty (no text layer, S-14 D2). A PDF with any text layer keeps plain extraction, even if it holds only a page number (a known gap; corrected at build time 2026-11-16: the gap check's "fewer than 20 words" trigger would have sent short text PDFs to OCR). Render the first 10 pages with `pypdfium2` at 200 dpi, in greyscale, honouring `/Rotate`, without annotations or form fields; a page that would be over 40,000,000 pixels at 200 dpi is rendered at the largest scale that fits. Each page goes through R8's Tesseract call. Pages are joined by an empty line and R4 runs on the joined text. `method` `"pdf_ocr"`, `pages` the PDF's total page count. `pypdfium2` failing to open or render is `reject`, `"corrupt"` (R3). Encrypted PDFs never reach Scribe (AG-2 R3). If Tesseract is not installed, an empty PDF keeps R2's outcome (`needs_review`, `"no_text"`), logged at ERROR (S-14 D6).
- **R10 (too little text and Tesseract failures; S-14 R4).** OCR text (R8, or R9 over all pages together), after R4, with fewer than 20 words is `needs_review`, `"no_text"`: a word is a whitespace-separated token holding at least 3 letters by `str.isalpha` ("Python3" counts, "C++" does not); exactly 20 passes. This applies only to OCR; text-layer PDFs and DOCX keep R2. Any Tesseract failure (`TesseractNotFoundError`, a timeout, which pytesseract reports as `RuntimeError`, or any other `TesseractError`, such as missing English data) is `retry`, and the partial work is dropped, except a missing binary on an empty PDF (R9, D6); a missing binary is also logged at ERROR, since it is a configuration fault; after the Conductor's last attempt the run fails (S-8 shows `failed`).
- **R11 (no output, logs; S-14 R6).** `needs_review`, `retry` and `reject` carry only a reason, as in the agent contract; nothing is written. A re-run after `needs_review` OCRs again (R5 only reuses stored text, and returns the stored `method` and `pages` with it). Logs give the document id, method, page count, pages OCR'd, word count and seconds taken; never the text. The Tesseract version is logged once when the worker starts; it is not stored per document.

## 7. Edge cases
- A scanned PDF with no text layer (R9 OCR; R10 review if too little text); a scanned PDF whose text layer holds only a page number (plain extraction, a known gap).
- A DOCX with tables, nested tables and merged cells (R7); with text boxes (not extracted).
- A 30-page PDF (no page limit; the upload is capped at 10 MiB).
- Text with ligatures (`ﬁ` stays), soft hyphens (removed), no-break spaces (become spaces).

## 8. Decisions (D) and open questions (OQ)
- D1. Headers and footers are kept; they rarely hold skills but removing them risks losing contact lines AG-4 must redact.
- D2 (2026-11-15, gap check). Line breaks are kept (R4) so AG-4 can redact by line and Scout's whole-word matching (S-4 R6) is unaffected.
- D3. OCR (S-14) has its own design (`S-14.md`, 2026-11-16): R8 to R11 here.
- No open questions.

## 9. Acceptance tests
Contract tests `tests/agents/test_ag3_extraction.py`, written by the build task before its code, with PDF and DOCX fixtures made at test time (`python-docx` for DOCX; a small hand-written PDF): R2, R3, each step of R4, R6 page joining and count, R7 order, tables, headers and footers, R5. AC-21 checks that a refused file is never extracted. `eval/extraction_accuracy.py` (skill recall downstream) was planned for Phase 3 and **was not built** (a known gap, recorded 2026-12-05); OCR accuracy alone is checked by `tests/test_s14_ocr_accuracy.py`.
