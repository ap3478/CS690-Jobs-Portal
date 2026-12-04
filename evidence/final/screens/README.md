# Screens: both stories after a backend restart (handout 5d)

## The check: Abraham Eapen, 2026-12-04, `make up` on a laptop

Taken by Abraham Eapen (Windows screenshot tool, cropped by hand to the part of the page that
shows the outcome) during the fresh-clone check (`../fresh-clone.md`), on the system started with
`make up` from a new clone of `main` at `b8f82af`: PostgreSQL 18.4, the real ClamAV, the app and
the worker in Docker. He followed the README's "Try the story" in a Windows browser, then ran
`make restart` (the app and worker were restarted at about 17:26 EST; the database kept running)
and reloaded. Every `*-after-restart.png` was taken between 17:35 and 17:42 EST, after that
restart. The resumes were two small DOCX files made for the demo (Alex: Java, kdb+, SQL;
Sam: Java, SQL).

| File | Visible outcome |
| --- | --- |
| `s3-flag-before-reject.png` | Before any move. S-3 AC-6 and AC-8: Alex (fit 100, meets the minimum) ranked 1st; Sam (fit 65) 2nd, flagged "Does not meet minimum", missing kdb+; both still under Applied. The Move drop-downs offer Screened first. |
| `s3-ranked-list-after-restart.png` | After the restart, the recruiter's whole posting page: the ranked list now holds only Alex, because Sam was Rejected (S-3 D6, INV-14); the pipeline below it shows the moves kept. |
| `s1-pipeline-after-restart.png` | After the restart. S-1 AC-1 and AC-3: Applied 0, Screened 1 (Alex), Rejected 1 (Sam, no Move form), Withdrawn 0; Alex's drop-down offers only the allowed next stage (Interview). |
| `s1-applicant-us-after-restart.png` | After the restart, Alex's own application page: status "Under review" (the applicant label for Screened, S-2), resume "Ready". |
| `s1-applicant-uk-after-restart.png` | After the restart, Sam's own application page: status "Not progressing", "You reached: Received", and a named contact for feedback (S-13). |

## Earlier pre-check: Claude Code, 2026-11-28, cloud sandbox (kept for the record)

The three files below were taken before the check above, in a setup that differed from `make up`
(no Docker, a stand-in virus scanner, the database not restarted). They are superseded by the
screens above. The original notes follow unchanged.

Taken 2026-11-28 by Claude Code (headless Chromium through Playwright, 1280 px wide, 2x) in a
cloud sandbox that has no Docker daemon. The setup there differed from `make up`, so **the team
should retake these with `make up` on a laptop before v1.0**:

- PostgreSQL 16 ran as a local process (not the `postgres:18.4` container), data in its own
  directory; it was **not** restarted, only the app and the worker were.
- The API and portal ran with `uvicorn jobsboard.api:app` and the worker with
  `python -m jobsboard.worker`, both from the repository.
- ClamAV is not installed in the sandbox, so a stand-in that answers every scan "OK" listened on
  port 3310. Everything else in the resume workflow (Porter, Sentinel's structural checks,
  Scribe, Warden, Scout, Gauge, Narrator, Herald) was the real code.

What was done, all through the portal pages:
1. `recruiter.us` created "Market data engineer", required skills Java, kdb+, preferred SQL.
2. `applicant.us` (Alex), `applicant.uk` (Sam) and `applicant.ie` (Jordan) read the privacy
   notice, applied and uploaded a Word resume each (Alex: Java, kdb+, SQL; Sam: Java, SQL;
   Jordan: Java, kdb+). The worker scored them 100, 65 (missing kdb+) and 70.
3. The recruiter moved Alex Applied → Screened (AC-1) and Jordan Applied → Screened → Interview
   → Rejected (AC-3).
4. The app and the worker were stopped (`/login` stopped answering), started again, and the
   pages were loaded fresh, signed in again. The screenshots below were taken then.

| File | Visible outcome |
| --- | --- |
| `s1-s3-recruiter-posting-after-restart.png` | S-3 AC-6/AC-8: Alex (100, meets minimum) ranked above Sam (65), Sam flagged "Does not meet minimum", missing kdb+, still at Applied; Jordan (Rejected) left out of the ranked list (S-3 D6). S-1 AC-1/AC-3: Alex under Screened, Jordan under Rejected; the Move drop-downs offer only the allowed next stages. |
| `s1-applicant-us-sees-screened-after-restart.png` | Alex's own list shows the new stage after the restart (S-2 label). |
| `s1-applicant-ie-sees-rejected-after-restart.png` | Jordan's own list shows the rejection after the restart (S-13). |

Found on the way (not fixed here; for the team): when the first stand-in answered in a format the
`clamd` client could not parse, the client's error text contained a NUL byte, recording the
`security_scan` step failed with `psycopg.DataError: PostgreSQL text fields cannot contain NUL
(0x00) bytes`, and that run stayed `running` at `security_scan` for good. Alex re-uploaded the
resume to get a score. A real clamd should not send such text, but the worker should strip NULs
from error text before saving it.
