# Gap check adjudication: S-14 (text from scanned resumes)

Each question from `S-14-gap-check-reply.md` is marked **Real gap** (then decided in `S-14.md`, `AG-2.md` or `AG-3.md`) or **Answered**. Adjudicated by Claude Code (Claude Opus 5.5) on 2026-11-16, for review by Aditya Pothuri. D1, D2, D3 and D5 were decided by Aditya before the check; no question needed a new decision from him. Two facts found while adjudicating changed the design: `documents.detected_type` has a CHECK, so migration `0017` is needed (§5 had said no schema change); and the 300 s job lock made the per-page Tesseract timeout 20 s, not 60 s.

| # | Verdict | Resolution |
| --- | --- | --- |
| 1 | Real gap | S-14 §4 and AG-1 R1: magic bytes; Sentinel checks Pillow agrees (AG-2 R5d). |
| 2 | Real gap | R1: progressive, CMYK, MPO accepted (MPO: first frame); 12-bit is decoded by Pillow or refused `corrupt` by AG-2 R5d. |
| 3 | Real gap | R1 and AG-2 R5d: JPEG 2000/XL are `unsupported_type` (other magic bytes); a bad CRC fails decoding, `corrupt`. |
| 4 | Real gap | §4 Built on: the uploaded name as it is (S-8). |
| 5 | Real gap | §8 D3: 40,000,000. |
| 6 | Real gap | R2: strictly more. |
| 7 | Real gap | R2: from the header, before decoding. |
| 8 | Real gap | AG-2 R5d: `MAX_IMAGE_PIXELS` = 40,000,000; the bomb error and warning become `corrupt` inside the decode check. |
| 9 | Real gap | AG-2 R5d: ClamAV, type, open, size, frames, decode; the first that applies decides. |
| 10 | Real gap | AG-2 R5d: `load()` with `LOAD_TRUNCATED_IMAGES` False. |
| 11 | Real gap | R2: multi-frame JPEGs pass; the first frame is used. |
| 12 | Real gap | §4: yes, one message for "not a file type we take". |
| 13 | Real gap | AG-3 R9: rendered pages are capped at 40,000,000 pixels; images inside a PDF are not checked. |
| 14 | Real gap | R2: no minimum; R4 decides. |
| 15 | Real gap | §4: Tesseract's defaults, no extra config. |
| 16 | Real gap | §4 and §8 D4: 20 s per page. |
| 17 | Real gap | AG-3 R10: `retry`; the run fails after the last attempt. |
| 18 | Real gap | AG-3 R10: `retry`, logged at ERROR; then the run fails. |
| 19 | Real gap | AG-3 R9: 200 dpi. |
| 20 | Real gap | AG-3 R9: 40,000,000 pixels. |
| 21 | Real gap | AG-3 R9: empty after normalization (corrected at build time from "fewer than 20 words", S-14 D6). |
| 22 | Real gap | AG-3 R9: any text layer blocks OCR (a known gap; corrected at build time, S-14 D6). |
| 23 | Real gap | AG-3 R9: an empty line. |
| 24 | Real gap | R6: a log line; the recruiter is not told (known gap). |
| 25 | Real gap | §8 D4: the 300 s job lock; 10 pages × 20 s. |
| 26 | Real gap | §8 D4: proposed by Claude Code in the design step, adjudicated here; not a decision of Aditya's. |
| 27 | Real gap | R3 and AG-3 R8: `exif_transpose`; flatten transparency onto white; convert other modes to RGB. |
| 28 | Real gap | §4: no orientation detection. |
| 29 | Real gap | R3: never. |
| 30 | Real gap | R4: whitespace tokens with at least 3 `str.isalpha` letters. |
| 31 | Real gap | R4: after normalization. |
| 32 | Real gap | R4: exactly 20 passes. |
| 33 | Real gap | R4: both, all pages together. |
| 34 | Real gap | R4: nothing stored; the file can be downloaded. |
| 35 | Real gap | §4: internal only. |
| 36 | Real gap | §9: generated at test time with a fixed seed from §10's settings. |
| 37 | Real gap | §9: generated at test time, DejaVu font installed in Docker and CI. |
| 38 | Real gap | R5: pooled per tier; clean and typical scored separately. |
| 39 | Real gap | §8 D5: not pinned; recorded by the test. |
| 40 | Real gap | §9: about a minute in CI; accepted. |
| 41 | Real gap | R5: reported, not asserted. |
| 42 | Real gap | §8 D5: `shutil.which`, as the ClamAV test skips. |
| 43 | Real gap | §8 D5: versions listed; Pillow listed directly. |
| 44 | Real gap | §8 D5 and §9: `Dockerfile` and `.github/workflows/ci.yml`, in the build. |
| 45 | Real gap | §9: approval is asked in the build plan; AGENTS.md lets Aditya approve. |
| 46 | Real gap | §9: the fixture and assertions are named. |
| 47 | Real gap | §8 OQ-1: not blocking; R6 logs. |
