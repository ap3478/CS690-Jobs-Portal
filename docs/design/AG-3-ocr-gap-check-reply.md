# Gap check reply: AG-3 (Scribe), revised for OCR

Reply of a fresh Claude Code subagent (Claude Opus 5.5), 2026-11-16, given one file holding `prompts/gap_check_prompt.md` (verbatim, with an instruction to read no other file and use no other tool) and the full text of `AG-3.md` as it stood before this check. Recorded verbatim. Verdicts are in `AG-3-ocr-gap-adjudication.md`.

---

These are the questions I would have to guess at to build AG-3 as written. They are not answered here. Most concern the OCR additions (R8 to R10).

**Choosing when to OCR a PDF (R9)**
1. Some PDFs have a text layer on some pages and only scanned images on others. R9 runs OCR only when the whole R6 text is empty, so the scanned pages give no text. Is that intended, or should OCR run per page when a page's text is empty?
2. R9 OCRs only the first 10 pages, but `pages` reports the total and §7 says "no page limit". For a scanned PDF of more than 10 pages, should the cut-off be recorded or flagged anywhere, for example as a field, a `needs_review`, or a log line? Or are pages 11 and later dropped silently?
3. Is R4 applied to each OCR'd page before the pages are joined, or to the joined text? And is R4 applied to image OCR text at all? R8 does not say.
4. A page can produce empty OCR output. Is it still joined with an empty line, leaving R4 to collapse it, or skipped?
5. What `pypdfium2` render settings should be used: draw annotations and form fields or not, colour or greyscale, and honour the page's `/Rotate`? Does the output image go through R8's EXIF and transparency steps, or straight to Tesseract?
6. Is there a cap on rendered page size or memory at 200 dpi? A page with a very large MediaBox could be huge.

**The "too little text" threshold (R10)**
7. How is a "word" tokenized: split on whitespace, or a regex?
8. What counts as a "letter": `str.isalpha()` including accented and non-Latin letters, or ASCII `[A-Za-z]` only? Do digits count? For example, does "Python3" or "C++" count?
9. Is the 20-word count taken on the R4-normalized text or the raw OCR output?
10. For `pdf_ocr`, is the count over all OCR'd pages combined or per page?
11. Does R10 apply only to OCR output? A text-layer PDF or DOCX with 3 words passes under R2's "a few stray characters still count as text". Please confirm.

**Tesseract errors and timeouts**
12. R3 says "Tesseract errors are R10's", but R10 covers only a timeout and a missing binary. What outcome should other Tesseract failures have? Examples:
   - a `TesseractError` from a bad image
   - missing `eng` traineddata
   - a non-zero exit
   Should they be `retry`, `reject` `"corrupt"`, or an exception?
13. pytesseract reports a timeout as a generic `RuntimeError` with a message string. Is matching on that message acceptable?
14. Is `timeout=60` per page? A 10-page scanned PDF could then take about 600 s. Is there an overall time budget per attempt, and does it fit the Conductor's attempt timeout?
15. If one page times out after other pages succeeded, is the whole run `retry` with the partial work thrown away?
16. A missing Tesseract binary is permanent, but R10 says `retry`. Should it also be raised or alerted as a configuration error, or only retried until the Conductor gives up?
17. Should Tesseract options be pinned: `--psm`, `--oem`, and tessdata fast or best? Is the binary path configurable, for example with `pytesseract.tesseract_cmd` or an environment variable?

**Image handling (R8)**
18. Is Pillow's `DecompressionBombError`/`MAX_IMAGE_PIXELS` treated as `"corrupt"`? Should the limit be raised, lowered or left at the default, given a 10 MiB PNG can decompress to a very large image?
19. If the EXIF data is malformed and `ImageOps.exif_transpose` raises, is that `"corrupt"`, or is the orientation step skipped?
20. Some images are not RGB or RGBA: CMYK JPEG, 16-bit PNG, palette or `P` mode with a transparency key, `LA`, `1`. Is converting them to RGB or L allowed? Or does it count as forbidden "clean-up"?
21. For an animated PNG (APNG) or other multi-frame image, is only the first frame OCR'd?

**PDF edge cases**
22. Encrypted PDFs: should the code try decrypting with an empty password? If that fails, is it `"corrupt"`, `needs_review`, or something else? The same question applies when `pypdf` succeeds but `pypdfium2` cannot open the file.

**Idempotency and data (R5, §5)**
23. "The same file always gives the same text" cannot hold for OCR if the Tesseract version or language data changes. Must the Tesseract version be pinned or recorded, for example in an OCR engine-version column?
24. Does the `extraction_method` column have a CHECK or enum that has to allow `"ocr"` and `"pdf_ocr"`? Is a schema migration in scope, and which file would it go in?
25. When R5 returns stored text, are `method` and `pages` read back from the row too?
26. After a `needs_review` result nothing is written, so a re-run OCRs again. Is that acceptable?
27. May non-text OCR metrics be logged, such as word count, pages OCR'd and duration? Or is no OCR-related logging allowed?

**Inputs, dependencies, tests and scope**
28. Does AG-2 already accept and pass on `detected_type` `"jpeg"` and `"png"`? Or must that change land first, and in which task?
29. `pytesseract`, `pypdfium2` and Pillow are not described as being in `requirements.txt`. Which versions should be pinned, and who approves adding them?
30. Which Tesseract binary version should be required, and how is it installed in CI?
31. Should OCR tests be skipped when the binary is missing, or must CI install it?
32. §9 lists no acceptance tests for R8 to R10. Which tests and fixtures are expected? For example:
   - an image of text generated at test time
   - a scanned PDF with no text layer
   - timeout and missing-binary simulation by mocking
   Which acceptance criterion from S-14 does this build task implement, and what is the stopping check?
33. Tesseract and rendering block the CPU. Is the agent's `run` synchronous, or must OCR be moved off the event loop, for example into a thread?
34. When the result is `needs_review` or `retry`, what does the agent return? Is it an `ExtractedText` with empty text, or only the outcome and reason from the AG-1 contract?
