# Gap check reply: limit on sign-in attempts

Reply of a fresh Claude Code subagent (Claude Opus 5.5), 2026-11-17, given one file holding `prompts/gap_check_prompt.md`'s prompt (verbatim) and the full text of `login-limit.md` as it stood before this check, and told to read no other file and use no other tool. Recorded verbatim. Verdicts are in `login-limit-gap-adjudication.md`.

---

**Source and authority**
1. A-22 doesn't exist yet in `evidence/evidence_log.md`, and the doc says the build adds it. Who writes that entry, and what does it say? That file is team-owned under AGENTS.md.
2. Section 8 has no list of open questions, only "No open question is answered here." Does that mean there are none, or were they left out?
3. Does `tests/test_login_limit.py` already exist? If not, who writes it, and is the root `conftest.py` fixture part of this build or the team's job?
4. Who edits `portal.md` and `architecture.md` to drop the gap, and with what wording? Is a LEDGER entry expected? The team writes LEDGER.md.

**`sign_in` and `SignInResult`**
5. What is `SignInResult`: a dataclass, NamedTuple or something else? Which module is it in? Is "neither" shown as both fields being `None`?
6. Does `sign_in` call the existing `authenticate` inside it, or replace it? Do any other callers of `authenticate` stay as they are?
7. Does `sign_in` normalize and hash the email itself, or does the caller pass it in already normalized?
8. Where does `now` come from: `datetime.now(timezone.utc)` in the route, or the database clock? Must it be timezone-aware?
9. How is `locked_for_seconds` rounded from `locked_until - now`? Is it always rounded up, so that 0.2 s left gives 1, or rounded some other way that is then raised to at least 1?
10. AGENTS.md says domain errors are exception classes, but `sign_in` never raises. Should there also be domain exceptions, such as `TooManyAttempts` or the existing invalid-credentials error, that the route raises after the commit? Or should the routes build the 401 and 429 responses directly?
11. Today, does a wrong password raise inside `transaction()` and roll back? What exactly has to change in the API and portal routes so the count commits and the 401 or 429 is returned after the transaction?

**API response**
12. Should the 429 be sent with `HTTPException(status_code=429, detail=..., headers={"Retry-After": ...})`, or does it need its own handler in `api.py`? When counts as "if needed"?
13. Apart from the 422 for a malformed body, does `POST /auth/login` run any other checks first, such as rate limiting or an already-signed-in check? Do any of them come before the lock check?

**Portal response**
14. When the 429 page keeps the email, is it the address as typed or the normalized one?
15. Should the portal's 429 also send a `Retry-After` header?
16. Where does "Too many attempts..." appear on the page: in the same spot and style as "Email or password is wrong."? Does the re-rendered form get a new login CSRF token, in the same way as the 401 page?
17. Is an email of only spaces counted as an empty field (401, not counted) or as a wrong password (counted)?

**Hashing and data**
18. Is the hash plain SHA-256 of the UTF-8 normalized email, written as lower-case hex? Or is a secret key or salt (HMAC) expected? An unsalted hash of an email can be reversed by guessing likely addresses.
19. Should `failures` default to 0 in the database (`server_default`), in the ORM, or both? Is `locked_until` required to be `TIMESTAMP WITH TIME ZONE` in both the migration and the model?
20. Should the revision ID be exactly `"0019"`, and what file name and message does the migration follow from the existing ones?
21. Should the table get any other columns, such as `updated_at` for later cleanup, or indexes? Or exactly the three columns listed?

**Rules and concurrency**
22. R6 creates the row before every attempt, even one that then succeeds and deletes it. Is that intended, or should a successful attempt with no row skip the insert?
23. R3 skips the password check while locked, so a locked reply comes back faster than a checked one. Is that acceptable? Locks apply to unknown addresses too, so it shouldn't show whether an account exists.
24. R4: when an expired lock is cleared, is that done by setting `locked_until = NULL` and `failures = 0` in the same locked row before the attempt is checked?
25. Do failures ever expire with time? For example, should 2 failures last month plus 1 today lock the address? Section 7 suggests yes. Please confirm.
26. Should registering an account, resetting or changing a password, or any other sign-in path clear or check the count? Are there other sign-in paths besides these two?
27. Should locks, or attempts while locked, be logged or recorded anywhere?

**Settings and tests**
28. Should `LOGIN_MAX_FAILURES` and `LOGIN_LOCK_MINUTES` be plain constants, or overridable from environment variables? May tests override them?
29. Do the tests run against real PostgreSQL with migrations applied? Or do they use `metadata.create_all` or SQLite, where `FOR UPDATE` and `ON CONFLICT` behave differently or need SQLite-specific SQL?
30. Should the autouse fixture empty `login_attempts` before each test, after each test, or both? How does it get a database connection: through an existing fixture or its own session?
