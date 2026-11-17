# Gap check adjudication: AG-3 (Scribe), revised for OCR

Each question from `AG-3-ocr-gap-check-reply.md` is marked **Real gap** (then decided in `AG-3.md` or `S-14.md`) or **Answered**. Adjudicated by Claude Code (Claude Opus 5.5) on 2026-11-16, for review by Aditya Pothuri. No question needed a new decision from Aditya.

| # | Verdict | Resolution |
| --- | --- | --- |
| 1 | Real gap | R9: whole text layer; mixed PDFs keep plain extraction (known gap). |
| 2 | Real gap | R11: a log line; S-14 R6. |
| 3 | Real gap | R9: R4 on the joined text; R8: R4 normalizes image text. |
| 4 | Real gap | R9: joined; R4 collapses it. |
| 5 | Real gap | R9: greyscale, `/Rotate` honoured, no annotations or forms; no R8 format steps. |
| 6 | Real gap | R9: capped at 40,000,000 pixels. |
| 7 | Real gap | R10: whitespace tokens. |
| 8 | Real gap | R10: `str.isalpha`; "Python3" counts, "C++" does not. |
| 9 | Real gap | R10: after R4. |
| 10 | Real gap | R10: all pages together. |
| 11 | Real gap | R10: OCR only; R2 for the rest. |
| 12 | Real gap | R10: every Tesseract failure is `retry`. |
| 13 | Real gap | R10: yes, any `RuntimeError` from pytesseract's call is a failure. |
| 14 | Real gap | R8 and S-14 D4: 20 s per page; 200 s at most, under the 300 s lock. |
| 15 | Real gap | R10: `retry`, partial work dropped. |
| 16 | Real gap | R10: also logged at ERROR. |
| 17 | Real gap | R8: defaults; found on `PATH`. |
| 18 | Real gap | R8 and AG-2 R5d: `jobsboard.images` sets 40,000,000; Sentinel already refused larger images. |
| 19 | Real gap | R8: skipped and logged. |
| 20 | Real gap | R8: converted to RGB; format steps, not clean-up. |
| 21 | Real gap | R8: first frame (animated PNGs are refused by AG-2). |
| 22 | Real gap | R9: encrypted PDFs never reach Scribe; pypdfium2 failing is `corrupt`. |
| 23 | Real gap | R11: the version is logged at worker start, not stored; R5 reuses stored text. |
| 24 | Real gap | S-14 §5: no CHECK; 8 characters fit. |
| 25 | Real gap | R11: yes. |
| 26 | Real gap | R11: yes, accepted. |
| 27 | Real gap | R11: the metrics listed. |
| 28 | Real gap | S-14 §9: AG-2 R5d is built in the same task. |
| 29 | Answered | S-14 §8 D5: versions pinned; approved by Aditya. |
| 30 | Answered | S-14 §8 D5: the CI runner's apt package. |
| 31 | Answered | S-14 §8 D5: CI installs it; local runs skip. |
| 32 | Real gap | S-14 §9: AC-20 and the accuracy test; contract tests listed; one task. |
| 33 | Real gap | S-14 §4 Built on: synchronous in the worker. |
| 34 | Real gap | R11: a reason only, as the contract. |
