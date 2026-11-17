# Gap adjudication: the portal

Verdicts on the 78 questions in `portal-gap-check-reply.md`, 2026-11-16, by Claude Code (Claude Opus 5.5), checked against the code. Every answer is in `portal.md`: §4.7 unless stated. No question needed a new decision from Aditya: each is answered by existing code, an earlier decision, or a design detail with no business effect (marked "design"). D4 and D5 were asked of Aditya before the check.

| Q | Verdict | Where / answer |
|---|---|---|
| 1 | Doc error, fixed | §4.2 now points to §4.4 Home |
| 2 | Answered | `docs/design/architecture.md`; personal clone, Aditya approves (§9) |
| 3 | Answered by process | Written in the design step by Claude Code with Aditya's approval, skipped; skips removed with his approval (§9) |
| 4 | Checked | `jinja2==3.1.6`, `python-multipart==0.0.32` are in `requirements.txt` |
| 5 | Design | `Portal: http://localhost:8000/` first in "Look around yourself" (§9) |
| 6–8 | Design, from code | Same dependencies; endpoints raise domain exceptions; portal validates `no_file`, `invalid_stage`; 507 response |
| 9 | Answered | The API is the truth; forms follow `allowed_next` |
| 10, 21 | Design | `next` in a hidden field only after validation; POST-to-page mapping |
| 11 | Design | Redirect home |
| 12, 13 | Design | Cookie reused across tabs; 403 login form with `csrf_login` |
| 14, 15 | Doc gap, fixed | `/login?done=signed_out`; expired session just clears |
| 16 | Design | 401, same text |
| 17 | Design | Stale cookie deleted |
| 18 | From code | No limit in the API; recorded as a known gap |
| 19 | Design | Raw cookie value |
| 20 | Design | Session, CSRF, role, existence, action (403 before 404) |
| 22 | Design | HTML 404/405 for portal prefixes only |
| 23 | Design | Headers on all portal responses; CSS cacheable |
| 24 | Answered | Only `POST /login` returns 401 |
| 25 | Design | 500s not caught |
| 26 | Design | Per-page `done` lists |
| 27 | Design | One message, naming the form |
| 28 | From code | 10 MiB (A-12), 5 files (S-8 D2); S-8's own check |
| 29 | Design | Closed posting shown, "This job is closed." |
| 30 | Design | Reads `hiring_manager_id` |
| 31–34 | From code + design | Always a notice (S-17); plain text paragraphs; both offices; `notice_changed` |
| 35 | From code | S-7 counts any application whatever its stage (`_existing`) |
| 36, 76 | From code + design | Full UTC timestamps; columns are timezone-aware |
| 37 | From code | No read state, no limit |
| 38, 39 | Design | "Example Group Jobs"; role labels; email fallback |
| 40 | Design | Field names and values |
| 41–43, 63 | From code | `derive_status`'s four statuses; S-8 "current"; size format |
| 44–46 | From code + design | 5-file limit; `accept` is a hint; 0-byte file uploaded, AG-1 refuses |
| 47 | From code | S-9 D5, any stage |
| 48 | From code | `allowed_next(Offer) = {Withdrawn}` |
| 49, 67 | Design | Stage values for recruiters, labels for applicants |
| 50, 51 | Design (D8) | Every posting, closed included; new `all_postings` |
| 52–54 | From code | Level is free text; offices from `OfficeRow`; S-6 refuses empty items (portal drops blanks), removes repeats; one field per error |
| 55, 56 | From code | S-3's list exactly; "Not scored yet" for all unscored |
| 57 | Design | All six sections shown |
| 58 | Doc gap, fixed | `invalid_stage` |
| 59, 69 | Design | `back` mapping |
| 60, 61 | From code | `invalid_posting` field `hiring_manager_email`; clearing allowed; closing twice is not an error (S-6 R7) |
| 62 | From code | `applications.jurisdiction` |
| 64, 65 | From code | Run and step statuses from `orchestrator/models.py`; reviewer by display name |
| 66, 68 | From code | No reason; 404 while erasing (architecture §4.4) |
| 70, 71 | Design | `created_at`; return type |
| 72 | Design | Plural wording |
| 73, 74 | From code | Unassigned manager 404 (S-11 `PostingNotFound`); applicant 403; Interview and Offer only |
| 75 | Design | `overflow-x: auto` containers |
| 77 | From tests | `run_inline` with `fake_context` (§9) |
| 78 | From code | AG-8 `stage_changed` text |
