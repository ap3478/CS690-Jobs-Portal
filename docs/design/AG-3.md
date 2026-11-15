# Agent design doc AG-3: Scribe (extraction)

**Stories:** S-8 (and S-14, stretch). **Owner:** Abraham. **LLM:** no.
**Status:** designed only. Contract: `docs/design/architecture.md` §4.1.

## 1. Problem
Skill extraction needs the resume's text. PDF and DOCX resumes must give usable text without the applicant converting them (E-18).

## 2. Scope
Extract plain text from a clean PDF or DOCX. OCR of scanned images is below the cut line (S-14).

## 3. Non-goals
- No layout analysis, no tables-to-structure, no translation (A-6: English only).
- No redaction (AG-4 does that).

## 4. Interface
`jobsboard.agents.extraction.ExtractionAgent`, `name = "extraction"`.
- Input: `ScanResult` (from AG-2).
- Output `ExtractedText`: `document_id: str`, `text: str`, `method: Literal["pdf", "docx", "ocr"]`, `pages: int`.
- Uses `pypdf` and `python-docx`; `OCR` adapter (Tesseract) only when the OCR flag is on.

## 5. Data
Writes `documents.extracted_text` and `extraction_method`. The text is personal data and cascades with the application.

## 6. Rules
- **R1.** Reads only from `clean/` (never `quarantine/`).
- **R2.** `needs_review`, reason `"no_text"`, when the extracted text is empty after trimming and OCR is off.
- **R3.** `retry` on an OCR timeout (stretch only).
- **R4.** Text is normalized to Unicode NFC with runs of whitespace collapsed; nothing else is changed.
- **R5 (idempotent).** Same document gives the same text.

## 7. Edge cases
- A scanned PDF with no text layer (R2, or OCR when S-14 is in).
- A DOCX with text in tables and text boxes (include table cells; text boxes are a known gap).
- A 30-page PDF (no page limit; size is already capped by AG-1).

## 8. Decisions (D) and open questions (OQ)
- D1. Headers and footers are kept; they rarely hold skills but removing them risks losing contact lines AG-4 must redact.
- No open questions.

## 9. Acceptance tests
Contract tests `tests/agents/test_ag3_extraction.py` (not yet written) with fixture PDF and DOCX resumes; AC-20 (S-14) when OCR is in. `eval/extraction_accuracy.py` measures skill recall downstream.
