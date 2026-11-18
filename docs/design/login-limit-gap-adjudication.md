# Gap adjudication: limit on sign-in attempts

Verdicts on the 30 questions in `login-limit-gap-check-reply.md`, 2026-11-17, by Claude Code (Claude Opus 5.5), checked against the code. Answers are in `login-limit.md` §4.1 unless stated. No question needed a new decision from Aditya: A-22 settled the policy; the rest are code facts or design details.

| Q | Verdict | Answer |
|---|---|---|
| 1 | Process | A-22 was written with Aditya's decision (personal clone; he approves record changes); the text is in the evidence log |
| 2 | Answered | There are none |
| 3 | Process | The tests were written in the design step, skipped; the conftest fixture is part of the build (approved by Aditya) |
| 4 | Process | Claude Code edits both, and the LEDGER entry, as for every change in this clone |
| 5–9 | Design | Frozen dataclass in `auth/service.py`; both `None` means a refusal; `sign_in` normalizes and hashes; `now` from the caller, timezone-aware; rounded up, at least 1 |
| 10, 12 | Design | `TooManyAttempts(retry_after_seconds)` in `auth/web.py`, raised by the API route after the transaction, with a handler in `api.py`, as `InvalidCredentials` is |
| 11 | From code | Yes: `login` raises `InvalidCredentials` inside `transaction()`; both routes now decide inside and raise or render after |
| 13 | From code | None |
| 14–17 | Design | Email as typed; `Retry-After` on the portal's 429 too; same alert box, same login token handling; an email or password of only spaces is "empty" (not counted) in the portal |
| 18 | Design | Plain SHA-256 hex: employee addresses are not secret, and a key would add a secret to manage for no protection |
| 19–21 | Design | Both defaults; timezone-aware in both; `0019`, `0019_login_attempts.py`; exactly three columns |
| 22 | Design | Intended: one code path; a success deletes the row |
| 23 | Design | Accepted: locks apply to unknown addresses too |
| 24 | Design | Yes |
| 25 | Confirmed | Failures never expire; only a success or a lock resets them |
| 26 | From code | Only these two paths sign in; setting a password (`jobsboard.users`) does not touch the count |
| 27 | Design | One INFO log line when an address is locked, without the address or its hash |
| 28 | Design | Plain constants; tests do not override them |
| 29 | From code | Real PostgreSQL, migrated by the root conftest |
| 30 | Design | Emptied before and after each test, in its own `transaction()` |
