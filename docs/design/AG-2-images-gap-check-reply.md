# Gap check reply: AG-2 (Sentinel), revised for images

Reply of a fresh Claude Code subagent (Claude Opus 5.5), 2026-11-16, given one file holding `prompts/gap_check_prompt.md` (verbatim, with an instruction to read no other file and use no other tool) and the full text of `AG-2.md` as it stood before this check (the built R1 to R8 and the new R5d). Recorded verbatim. Verdicts are in `AG-2-images-gap-adjudication.md`.

---

These are the questions I would have to guess at to build AG-2 (Sentinel) from this doc. I have not answered any of them.

**Scope and dependencies**
1. The status line says there is "new scope (`docs/proposal_followup.md`)". What is that scope, and does any of it change AG-2's rules?
2. Pillow is not listed in `requirements.txt` (only `pypdf` is named). May I add it, and which version?
3. Which acceptance criteria and tests cover R5d (images)? Section 9 lists only AC-21 to AC-23. Should the build task write image contract tests in `tests/agents/test_ag2_security_scan.py`, and under which AC numbers?
4. AC-31 is cited for "ClamAV down three times". Which test file holds it, and what exactly does it assert?

**Reason codes and the contract**
5. Is the set of reason codes closed? Where is it defined (enum, module)? Does S-8 D7 or the API already know `"image_too_large"`, or do I add it, and where?
6. What `detected_type` values can AG-1 produce besides `pdf`, `docx`, `jpeg`, `png`, `ole` and `unknown`? What happens to any other value?
7. Is `retry` / `reject` / `ok` a returned outcome or a raised exception? I am relying on AG-1 §4, which I cannot see.
8. Who sets `scan_status = "quarantined"` at first, and where does a clean result's `detected_type` come from on an R8 replay: a stored column, or recomputed?

**R1 (ClamAV)**
9. A clamd "size-limit reply" is mapped to `retry`, but it will fail the same way on all three attempts and end as a failed run. Is that intended, or should it be a `reject`, and with which reason?
10. Is the upload cap for images also 10 MiB, so D1's "stream limit far above the cap" still holds?

**R4 and R5a (DOCX)**
11. A valid ZIP with no `[Content_Types].xml` or no `word/document.xml`: is that `corrupt`, `unsupported_type`, or a pass?
12. During R5a decompression, what is a CRC error, an unsupported compression method, an encrypted ZIP entry, or a duplicate entry name: `corrupt` or `zip_bomb`?
13. Is the 10,000-entry count taken from the central directory, or counted while decompressing? Is the 100 MiB / 100× cap measured per entry as well as in total?

**R5b (DOCX active content)**
14. What exactly is the list of "macro-enabled or template" main content types? Just docm, dotx and dotm, or more?
15. Are part-name matches (`vbaProject.bin`, `word/activeX/`, `word/embeddings/`) case-insensitive, as OPC part names are? Does `vbaProject.bin` count at any path?
16. Other embedded or external parts are not listed. Are they allowed? Examples: OLE objects outside `word/embeddings/`, `customUI`, external `frame` / `image` relationships.

**R3, R4 and R5c (PDF)**
17. Does pypdf run in `strict` mode? A PDF that opens only with warnings: `corrupt` or pass?
18. If pypdf raises something other than its read error (RecursionError, MemoryError, a generic exception), is that `corrupt`, `retry`, or a crash?
19. Action types other than JavaScript/Launch (refused) and GoTo/URI/SubmitForm (allowed) are not named. Are these allowed: `/GoToR`, `/GoToE`, `/ImportData`, `/ResetForm`, `/Rendition`, `/Movie`, `/Sound`, `/Hide`, `/Named`?
20. Must chained actions (`/Next`) and form-field `/AA` (on fields as well as widget annotations) be followed?
21. Does an encrypted PDF that opens with an empty user password still count as `encrypted`? I am assuming yes.
22. D4 accepts the PDF-bomb gap. Is there still a parse timeout or memory limit for the step, and what outcome does exceeding it give?

**R5d (images)**
23. How exactly should the "decompression-bomb error" be turned on? Should I set `Image.MAX_IMAGE_PIXELS` globally to 40,000,000 (which affects every Pillow user in the process), and treat the warning as an error? Pillow by default only raises at twice the limit.
24. Should `DecompressionBombError` map to `image_too_large` or `corrupt`?
25. If Pillow's detected format differs from `detected_type` (for example the file is labelled jpeg but Pillow reads it as PNG), what is the outcome and reason?
26. Should a multi-frame JPEG (MPO) also be refused as `unsupported_type`, or only animated PNG?
27. Zero or negative dimensions, or unusual modes (CMYK, 16-bit, palette with transparency): pass, or `corrupt`?
28. Should images with large or compressed metadata (EXIF, iCCP, zTXt, XMP) be checked or stripped, or ignored?
29. Is "over 40,000,000" strict, so that exactly 40,000,000 pixels passes? And is this the same number as S-14 R2?

**R6, R7 and R8 (storage and idempotency)**
30. In R6, which comes first: updating the row or deleting the file? If the delete fails, is it `retry`, or still `reject`?
31. In R7, a hash mismatch after the move gives `retry`, but the file is already in `clean/`. The next attempt goes through R8 to "finish R7" and finds the same mismatch. After the last attempt, should the file stay in `clean/` with a `quarantined` row, go back to quarantine, or be deleted?
32. Should the agent check the quarantined file's SHA-256 or size against `StoredFile` before scanning, as well as after the move?
33. In R8, what happens when the row is `quarantined` but the file is in neither `quarantine/` nor `clean/`?
34. In R8, a `refused` row returns the stored reason. Does that path also re-delete any leftover quarantine file?

**Data and logging**
35. What format and timezone does `scanned_at` use? Is it set on refusals? On a failed run?
36. For D5 logging: which logger name and level? Is anything logged on `ok`, or on a retry?
37. Should the file be opened twice (once for ClamAV, once for the structural checks), or read once and buffered?
