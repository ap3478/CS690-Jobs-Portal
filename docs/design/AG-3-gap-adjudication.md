# Gap check adjudication: AG-3 (Scribe)

Each question from `AG-3-gap-check-reply.md` is marked **Real gap** (then decided in `AG-3.md`) or **Answered**. Section references are to the revised `AG-3.md`. Adjudicated by Claude Code (Claude Opus 5.5) on 2026-11-15, for review by Aditya Pothuri.

| # | Verdict | Resolution |
| --- | --- | --- |
| 1 | Real gap | §4 Built on (AG-1 §4): `run(input, ctx)`, synchronous; class attribute `name`. |
| 2 | Real gap | §4 Built on: `AgentResult.status` and `reason` carry `needs_review` and `retry`. |
| 3 | Real gap | §4 lists `ScanResult`'s fields. |
| 4 | Real gap | §4: cannot happen; AG-2 passes only clean files. |
| 5 | Real gap | R1: a key outside `clean/` raises; a missing file is `retry`. |
| 6 | Answered | `jobsboard.agents` exists (`base.py`); `name` is a class attribute (§4). |
| 7 | Real gap | §4: from `detected_type`; only PDF and DOCX reach Scribe (AG-2 R2). |
| 8 | Real gap | R3: `reject`, `"corrupt"`; encrypted files never reach Scribe (AG-2 R3). |
| 9 | Real gap | §7: no limit beyond the 10 MiB upload cap. |
| 10 | Real gap | R2: exactly zero characters after R4. |
| 11 | Real gap | R2: `"no_text"` is the only one. |
| 12 | Real gap | R4 and D2: line breaks kept; spaces within a line collapsed; blank lines collapsed to one. |
| 13 | Real gap | R4: stripped at both ends. |
| 14 | Real gap | R4: `str.isspace`; zero-width and soft hyphen deleted; other controls become spaces. |
| 15 | Real gap | R4: NFC only; ligatures stay. |
| 16 | Real gap | §3: not rejoined. |
| 17 | Real gap | R6 and §4: plain mode; pypdf 6.21.4. |
| 18 | Real gap | R6: an empty line. |
| 19 | Real gap | R6: total page count. |
| 20 | Real gap | R6 and D1: kept. |
| 21 | Real gap | R7: `docProps/app.xml` `<Pages>`, else 1. |
| 22 | Real gap | R7: all sections and types; headers before, footers after; each distinct text once. |
| 23 | Real gap | R7: row by row, `" | "` between cells; nested included; repeated merged cells once. |
| 24 | Real gap | R7: hyperlink text included (python-docx's `Paragraph.text`); footnotes, endnotes and comments not. |
| 25 | Real gap | R7: excluded (known gap); no test asserts it. |
| 26 | Real gap | R7: document order. |
| 27 | Real gap | §3 and D3: out of scope. |
| 28 | Real gap | §3: no flag until S-14. |
| 29 | Real gap | §3: no OCR adapter; R3 (old OCR timeout) removed. |
| 30 | Real gap | Not applicable while OCR is out (D3). |
| 31 | Real gap | Not applicable while OCR is out (D3). |
| 32 | Real gap | §4 and §5: the agent writes its own columns through `jobsboard.db.documents`. |
| 33 | Real gap | S-8 §5 (migration `0007`) creates them, `pages` included. |
| 34 | Real gap | §5: the cascade comes with the `documents` table (S-8 §5). |
| 35 | Real gap | §5: nothing. |
| 36 | Real gap | R5: the stored text is returned; nothing is overwritten. |
| 37 | Real gap | §5: never logged. |
| 38 | Real gap | §3: passed through unchanged. |
| 39 | Answered | `pypdf` and `python-docx` are in `requirements.txt`; no `pytesseract` (OCR is out). |
| 40 | Real gap | §9: the build task writes contract tests first; fixtures made at test time. |
| 41 | Real gap | §9: AG-3 is checked by its contract tests and by AC-14 / AC-21 to AC-23 (S-8 §9). |
| 42 | Real gap | §9: Phase 3, no target yet. |
| 43 | Answered | §8: still none; the gaps above were details, now decided. |

Totals: 40 real gaps decided; 3 answered.
