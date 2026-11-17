# Gap check reply: S-14 (text from scanned resumes)

Reply of a fresh Claude Code subagent (Claude Opus 5.5), 2026-11-16, given one file holding `prompts/gap_check_prompt.md` (verbatim, with an instruction to read no other file and use no other tool) and the full text of `S-14.md` as it stood before this check. Recorded verbatim. Verdicts are in `S-14-gap-adjudication.md`.

---

These are the questions I would have to guess at to build S-14 from this design doc alone. I have not answered any of them.

**Type detection (Porter, R1)**
1. Which byte signatures count as "JPEG" and "PNG"? Is the magic number enough, or must Pillow agree as well?
2. Are these JPEG variants accepted as "jpeg": progressive, CMYK, 12-bit, and the MPO files many phones produce (Pillow reports MPO as more than one frame)?
3. Are these near-image formats refused as `unsupported_type` or treated some other way: JPEG 2000, JPEG XL, and a PNG with a bad CRC?
4. Download serves `image/jpeg` and `image/png`. What filename and extension go in Content-Disposition when the uploaded name's extension disagrees with the detected type?

**Image safety (Sentinel, R2/D3)**
5. Does "40 megapixels" mean 40,000,000 pixels or 40 × 2^20?
6. Does "over" mean strictly greater, so that exactly 40 MP is accepted?
7. Is the pixel count taken from the header dimensions before decoding (to stop decompression bombs), or after?
8. Should Pillow's own `MAX_IMAGE_PIXELS` check and its `DecompressionBombWarning` be turned off, kept, or treated as `corrupt`?
9. In what order do the checks run: ClamAV, size, pixel count, decode, frame count? Which reason wins when several apply, for example an animated PNG over 40 MP, or a corrupt file that is also infected?
10. What exactly is a "full decode"? Is `Image.load()` enough? Must `LOAD_TRUNCATED_IMAGES` stay False, so a truncated JPEG counts as `corrupt`?
11. The single-frame rule says nothing about JPEG. Are multi-frame JPEGs, such as phone MPO files, refused as `unsupported_type`, or is only the first frame used?
12. Is it intended that an animated PNG is refused with the message "not a PDF, DOCX, JPEG or PNG file", even though it is a PNG?
13. Do any of the image safety rules (pixel limit, decode check) apply to images inside PDFs, or to the PDF pages we render for OCR?
14. Is there a minimum image size, or does a tiny image simply fall to R4?

**OCR (Scribe, R3, D2, D4)**
15. What Tesseract settings should be used: page segmentation mode, OCR engine mode, any extra config?
16. Is there a per-image or per-page timeout?
17. What happens when Tesseract fails or times out at runtime: `needs_review` with `no_text`, an error status, or something else?
18. If Tesseract is not installed in production, what happens to an image upload or a scanned PDF: an error, `no_text`, or a refusal?
19. At what DPI or scale does pypdfium2 render PDF pages? The measure used about 200 dpi for images only.
20. Is there a pixel cap on rendered pages, for example a very large page size?
21. What counts as an "empty" text layer: zero characters, whitespace only, or empty after AG-3 R4 normalization?
22. Does a stray character, page number or scanner watermark count as text and so block OCR?
23. How are the OCR texts of several pages joined: a separator, a form feed, a newline?
24. For a scanned PDF over 10 pages, is the cut recorded anywhere (a flag, a note, a log line)? Does the recruiter learn that pages 11 and later were not read?
25. The "Conductor's step time" behind D4 is never given. What is it, and does Scribe have to enforce a total time budget?
26. D4 names no decider, unlike D1, D2, D3 and D5. Is it actually decided?
27. Exactly how are EXIF orientation and transparency handled? Is `ImageOps.exif_transpose` the intended method? Are LA images, palette images with transparency and 16-bit images flattened onto white the same way as RGBA? How are CMYK images converted?
28. Should Tesseract's orientation detection (OSD) or auto-rotation be used, or is it definitely off, since §3 rules out pre-processing?
29. Should OCR apply to a DOCX whose resume is only an embedded image? I assume not, but the doc does not say.

**Too little text (R4)**
30. How is a "word" tokenized for the 20-word count? Does "letters" mean ASCII A–Z only, or any Unicode letter? Do digits or mixed tokens such as "C++" or "kdb+" count?
31. Is the count taken on the raw OCR text or on the normalized text?
32. Is exactly 20 qualifying words enough to pass?
33. Does R4 apply to `pdf_ocr` as well as `ocr`, and to the combined text of all pages or to each page?
34. When R4 triggers, what is stored? Is `extraction_method` set to `ocr`/`pdf_ocr` or left null? Is the poor OCR text kept for the recruiter or thrown away?

**Downstream agents**
35. Should Warden, Scout, Gauge, Narrator or the recruiter view show that text came from OCR (lower confidence), or is `extraction_method` purely internal?

**Accuracy test (R5, D1, §10)**
36. Where are the 12 synthetic resumes and the scripts? §10 says they are "kept with the build's accuracy test", but they do not exist yet. Should I recreate them? If so, with what names, skills, layouts, fonts and distortion settings?
37. Should the images be committed as fixtures or generated at test time? Generating them depends on fonts and is not deterministic across machines.
38. How is the pass rate computed: pooled over all skills, or per resume? Are "clean" and "typical" scored separately against 95% and 90%?
39. Must the test pin or check Tesseract 5.5.0? The apt `tesseract-ocr` package in the Docker image or CI runner may be a different version.
40. Is the time the accuracy test adds to CI acceptable (24 or more images at about 2.5 s each, up to 14 s for one)?
41. Is the very poor photo tier also tested, for example asserting that it goes to review?
42. How should tests detect a missing Tesseract (`shutil.which` or `pytesseract.get_tesseract_version`)? Is there a shared skip marker or naming convention to copy from the ClamAV test?

**Dependencies, files and process**
43. What version pins should `pytesseract`, `pypdfium2` and Pillow get in `requirements.txt`? Should Pillow be listed directly, or only arrive through the other two?
44. Which Dockerfile and CI workflow files get the `tesseract-ocr` / `tesseract-ocr-eng` packages, and am I allowed to edit them?
45. The doc expects `tests/test_s8_rules.py:162` to change, "for Aditya's approval in the build plan". Has that approval been given, and does it override the rule that tests are never edited?
46. AC-20 already exists and is skipped. What fixture image does it use, and what exactly does it assert? I need that to match the new error messages and `extraction_method` values.
47. Does OQ-1 (no real phone photos have been measured) block the build? Does it need any logging or flagging so real results can be checked later?
