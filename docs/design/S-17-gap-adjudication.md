# Gap check adjudication: S-17

Each question from `S-17-gap-check-reply.md` is marked **Real gap** (then decided in `S-17.md`) or **Answered**. Section references are to the revised `S-17.md`. Adjudicated by Claude Code (Claude Opus 5.5) on 2026-11-15, for review by Aditya Pothuri. Decisions taken by Aditya in the session are marked **(Aditya)**.

| # | Verdict | Resolution in S-17.md |
| --- | --- | --- |
| 1 | Real gap | §4 and D3: no ISO list; two letters A–Z that are not UK or EEA → OTHER; anything else → EU. |
| 2 | Real gap | §4: empty or whitespace → EU. |
| 3 | Real gap | D3: `UK` → GB; `EL` → GR. |
| 4 | Real gap | §4: country strings (or `None`); it calls `of_country`. |
| 5 | Real gap | §4: hard-coded as of 2026-11-15; changed by a code change. |
| 6 | Real gap | §4 Built on: both NOT NULL. |
| 7 | Answered | §4 Built on: all exist (Phase 0 step 5, S-6). |
| 8 | Real gap | §4 Built on: offices and entities listed; seeded users per office. |
| 9 | Real gap | §3 and R2: employees only; postings never move. |
| 10 | Answered | §4 Built on: S-6's `office_id` field in the request. |
| 11 | Real gap | §4: exactly `"2026-11-15"`; changed with AG-4's profiles. |
| 12 | Real gap | §4: profile version plus a hash of the rendered text. |
| 13 | Real gap | §4: yes, the text changes. Postings cannot move (§3). |
| 14 | Real gap | §7: a setting or office change; the test changes `PRIVACY_CONTACT_EMAIL`. |
| 15 | Real gap | R4: one English plain-text template, filled in. |
| 16 | Real gap | D5 **(Aditya)**: retention 180 days, transfer basis decided, contact `privacy@example.com`; nothing is a placeholder. |
| 17 | Real gap | R4: "filling vacancies with suitable internal candidates". |
| 18 | Real gap | §4: `llm_allowed` is passed in, computed by the same rule as AG-4 R8; never true under Q-13's default. |
| 19 | Real gap | R4: OTHER says no transfer; UK/EU use `transfer_basis` (A-16). |
| 20 | Real gap | R3 and D4: the posting office's entity; joint control is a real-launch question. |
| 21 | Real gap | §4: office rows and settings in; pure. |
| 22 | Real gap | §4: `Controller{legal_entity, office_name, contact_email}`. |
| 23 | Real gap | R5: yes. |
| 24 | Real gap | §4: any signed-in user gets the notice as if applying. |
| 25 | Real gap | §4: 200 for open and closed. |
| 26 | Answered | §4: S-6's body. |
| 27 | Real gap | §4: S-7 already parses the raw body after the sign-in checks. |
| 28 | Real gap | §4: not a JSON object → FastAPI's 422; `"true"` or `1` → `notice_not_acknowledged`. |
| 29 | Real gap | §4: ignored. |
| 30 | Real gap | §4: the GET body, `posting_id` included. |
| 31 | Real gap | D6: those test setups change at build, approved in its plan. |
| 32 | Real gap | §4: in the domain; `NoticeNotAcknowledged`. |
| 33 | Real gap | §4: only `jurisdiction`. |
| 34 | Real gap | §4: only `GET /applications/{id}` and the apply response. |
| 35 | Real gap | §4 Built on: `isoformat()` UTC, as S-7. |
| 36 | Answered | §5: Alembic (S-6 §4 Built on). |
| 37 | Real gap | §5 lists types, nullability and CHECKs. |
| 38 | Real gap | §5: NULL; `lawful_basis` NULL too. |
| 39 | Real gap | §5: cannot happen; offices are NOT NULL and applications point at real users and postings (S-7). |
| 40 | Real gap | R2: in code, with a test. |
| 41 | Real gap | §9: the build task writes them (tests come before code there). |
| 42 | Real gap | §9: a team member; AC-24, AC-25 wait for Warden, AC-27 for Scout. |
| 43 | Real gap | §4: one order covers both; Warden only reads (AG-4 §2). |

Totals: 38 real gaps decided; 5 answered. Decisions by Aditya: A-15, A-16, the privacy contact (D5).
