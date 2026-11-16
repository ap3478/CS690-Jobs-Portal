# Gap check adjudication: S-8

Each question from `S-8-gap-check-reply.md` is marked **Real gap** (then decided in `S-8.md`, or kept as an open question) or **Answered** (naming where it is answered). Section references are to the revised `S-8.md`. Adjudicated by Claude Code (Claude Opus 5.5) on 2026-11-15, for review by Aditya Pothuri. Decisions taken by Aditya in the session are marked **(Aditya)**.

| # | Verdict | Resolution in S-8.md |
| --- | --- | --- |
| 1 | Real gap | §9: three tasks; AC-14 first. The files the build may change are listed. |
| 2 | Real gap | §9: the AC tests are written now, in this design step, and skipped; a team member removes the skips. |
| 3 | Real gap | §9 and AG-2 §9 name the tests; AC-14 is the upload and download, AC-23 adds the clean scan record. |
| 4 | Real gap | §9: `eval/upload_reliability.py` is Phase 3, not part of these tasks. |
| 5 | Answered | §4 Built on: `python-multipart`, `pypdf`, `python-docx` and `clamd` are already in `requirements.txt`. |
| 6 | Real gap | §4 Built on: the session cookie and roles (S-6 §4). |
| 7 | Real gap | §4: 401 signed out, 403 wrong role, exact bodies via S-1 D5. |
| 8 | Real gap | §4 and R5: own application only; another's is 404 `application_not_found`. |
| 9 | Real gap | §4: the application's applicant or any recruiter; same fields. |
| 10 | Real gap | D3 **(Aditya)**: any recruiter, until Q-12. |
| 11 | Real gap | §3 and §4: applicants cannot download or delete; deletion is erasure (S-9). |
| 12 | Real gap | §4: field `file`. |
| 13 | Real gap | §4: unknown or not own → 404; Rejected → 409 `application_closed`. |
| 14 | Real gap | §4: the application must exist (S-7); upload is a separate request. |
| 15 | Real gap | §4: `uuid4().hex`; no `Location` header. |
| 16 | Real gap | R1: only size (and storage full) is checked in the request; the rest is decided in the workflow. |
| 17 | Real gap | §4: 413 `too_large`, 507 `storage_full` **(Aditya)**; the other refusals arrive later as `refused`. |
| 18 | Real gap | D7 and AG-1/AG-2 R1 to R5: content only, never extension or declared type; `.docm` refused as active content; encrypted PDF (any password) and password-protected DOCX refused as `encrypted`; 0 bytes refused as `empty`. |
| 19 | Real gap | D1: 10 MiB (A-12), inclusive; setting `MAX_UPLOAD_MB` in `settings.py` / `.env`. |
| 20 | Real gap | §5: last path component, control characters removed, at most 255, never trusted. |
| 21 | Real gap | §7 and D2: kept as another document. |
| 22 | Real gap | D2 **(Aditya)**: at most 5 per application. |
| 23 | Real gap | D2 and R7 **(Aditya)**: the latest clean document (`current`). |
| 24 | Real gap | §5: `received`, `quarantined`, `clean`, `refused`. |
| 25 | Real gap | D6: the API's `status` is derived from `scan_status` and the run. |
| 26 | Real gap | D7 lists every reason and message. |
| 27 | Real gap | D7: a display message (`refused_message`) built from the code (`refused_reason`). |
| 28 | Real gap | §4: `null`. |
| 29 | Real gap | AG-2 R1 and D6: retried 3 times, then `status = "failed"`. |
| 30 | Real gap | AG-3 §5: an extraction failure changes no scan status and does not block download of a clean file. |
| 31 | Real gap | §4: oldest first; refused documents are shown to both (OQ-1 is about notification only). |
| 32 | Real gap | §4: bytes; lowercase hex. |
| 33 | Real gap | §4: one 404 body for all three. |
| 34 | Real gap | §4 lists the headers. |
| 35 | Real gap | §3: erasure is S-9 (AG-9); the row cascades with the application. |
| 36 | Real gap | AG-1/AG-2/AG-3 §4 (their gap checks fixed those docs too). |
| 37 | Real gap | §4 Built on and D5: the Conductor's worker. |
| 38 | Real gap | §4 Built on: tests use `run_inline`. |
| 39 | Real gap | D5: Porter, then Sentinel, then Scribe; Scribe reads only `clean/`. |
| 40 | Real gap | AG-2 §4 and §9: ClamAV; tests use a fake scanner that flags the EICAR string. |
| 41 | Real gap | AG-3 §4 and §5: `pypdf` and `python-docx`; `documents.extracted_text`, plain text. |
| 42 | Real gap | §7: the Conductor records each step; agents are idempotent; an interrupted request leaves no row. |
| 43 | Real gap | §5 lists the columns. |
| 44 | Real gap | §4 Built on: PostgreSQL in Docker and local disk storage. |
| 45 | Real gap | §4 Built on: local disk, `JOBSBOARD_STORAGE_DIR`, keys `area/application_id/document_id`. |
| 46 | Real gap | AG-1 R4 and AG-2 R7: moved (atomic rename); nothing is left in `quarantine/`. |
| 47 | Real gap | R3: deleted at once (AG-1 R6, AG-2 R6). |
| 48 | Real gap | §4: computed as the portal stores the upload; AG-1 and AG-2 re-check it (AG-1 R3, AG-2 R7); not re-checked on download. |
| 49 | Answered | OQ-1 stays open (Q-14). |
| 50 | Answered | OQ-2 stays open (Q-12); D3 is the interim rule **(Aditya)**. |

Totals: 47 real gaps, decided in `S-8.md` and the agent docs; 3 answered (2 of them the open questions, kept open). New decisions by Aditya: D2, D3, D4 (A-14).
