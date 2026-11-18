# Design doc: limit on sign-in attempts

**Status:** built 2026-11-17; `tests/test_login_limit.py` passes (14); migration 0019. Designed 2026-11-17. Gap-checked 2026-11-17: `login-limit-gap-check-reply.md`, `login-limit-gap-adjudication.md` (answers in §4.1). Decided by Aditya Pothuri 2026-11-17 (A-22): 3 failed attempts, a 15-minute block, counted per account, and the person is told it is locked. Closes the "no login limit" gap noted in `portal.md` (LEDGER entries 72 and 73).

## 1. Problem
Neither sign-in path limits attempts: `POST /auth/login` (the API) and `POST /login` (the portal) accept any number of wrong passwords, so a password can be guessed without limit.

## 2. Scope
After 3 failed sign-ins in a row for one email address, both paths refuse sign-in for that address for 15 minutes, and say so.

## 3. Non-goals
- No limit per client address (IP). No CAPTCHA, no unlock command, no email to the account owner, no lock on accounts themselves (the `users` table is unchanged).
- Signed-in sessions are not ended by a lock.
- No change to session length, password rules or the sign-in response on success.

## 4. Interface
**Built on:** `auth/service.authenticate` (one password check even for an unknown email, so both answer equally fast), `normalize_email` (strip, lower case), `create_session`; the API's `POST /auth/login` (401 `{"detail": {"error": "invalid_credentials"}}`); the portal's `POST /login` (401 page "Email or password is wrong."; empty fields answered as a wrong password without checking, `portal.md` §4.7); `transaction()` (commit on success, roll back on an exception); PostgreSQL.

- `settings.LOGIN_MAX_FAILURES = 3`, `settings.LOGIN_LOCK_MINUTES = 15` (A-22).
- `auth/service.sign_in(s, email, password, *, now) -> SignInResult`, with exactly one of `user` (signed in; the caller creates the session in the same transaction) or `locked_for_seconds` (an int ≥ 1), or neither (wrong email or password). It never raises for a refusal, so the caller's transaction commits the count; the caller turns the result into its 401 or 429 after the transaction.
- **API:** `POST /auth/login` while locked: 429 `{"detail": {"error": "too_many_attempts", "retry_after_seconds": N}}` with header `Retry-After: N`. Otherwise unchanged.
- **Portal:** `POST /login` while locked: status 429, the login form again (email kept, password not) with "Too many attempts. Try again in M minutes." (M = N / 60 rounded up; "1 minute" when M is 1). The portal's own checks come first, unchanged: its login CSRF check (403), then empty fields (401, not counted).
- The API's 422 for a malformed body (not JSON, missing field, not a string) is unchanged and not counted.

### 4.1 Details (settled by the gap check)
- `SignInResult` is a frozen dataclass in `auth/service.py` with `user: UserRow | None` and `locked_for_seconds: int | None`; both `None` means a wrong email or password. `sign_in` normalizes the email, hashes it, and calls the existing `authenticate` (unchanged); `now` is passed by the caller (`utcnow` by default), timezone-aware. `locked_for_seconds` is `ceil((locked_until - now).total_seconds())`, at least 1.
- Today the API's `login` raises `InvalidCredentials` inside `transaction()`, which would roll the count back. Both routes now call `sign_in` inside the transaction and raise or render after it. The API raises a new `TooManyAttempts(retry_after_seconds)` (in `auth/web.py`, beside `InvalidCredentials`), turned into the 429 by a handler in `api.py`; the portal renders its page. No check runs before the lock check in the API except the body's 422.
- Portal: the email is kept as typed; the 429 page also sends `Retry-After`; the message appears in the same alert box as a wrong password, and the form gets its login token as on the 401 page. An email or password of only spaces counts as empty (401, not counted).
- The key is the plain SHA-256 of the UTF-8 normalized email, lower-case hex (employee addresses are not secret; a keyed hash would add a secret to manage for no protection).
- `failures` defaults to 0 in the database and the model; `locked_until` is `timestamp with time zone` in both. Revision `0019`, file `0019_login_attempts.py`. Exactly the three columns; no index beyond the primary key.
- The row is created before every attempt and deleted on success (one code path). An expired lock is cleared (`locked_until = NULL`, `failures = 0`) in the locked row before the attempt is checked. Failures never expire with time; only a success or a lock resets them.
- A locked reply skips the password check, so it is faster; accepted, since unknown addresses are locked the same way.
- Only these two paths sign in; setting a password with `python -m jobsboard.users` does not touch the count.
- When an address is locked the API logs one INFO line, "sign-in locked for 15 minutes after 3 failures", without the address or its hash.
- The settings are plain constants; tests do not override them. Tests run on PostgreSQL migrated by the root conftest; its autouse fixture empties `login_attempts` before and after each test in its own `transaction()`.

## 5. Data
Migration `0019` (Alembic; `down_revision` `0018`): table `login_attempts`: `email_key` `String(64)` primary key (the SHA-256 hex of the normalized email; the address itself is not stored), `failures` integer not null default 0, `locked_until` timestamp with time zone, nullable. One row per address that has failed since its last success. Downgrade drops the table.

## 6. Rules
- **R1 (count).** Each failed sign-in (wrong password, or an email with no account) adds one to the address's count. Unknown addresses are counted the same way, so a lock never shows whether an account exists.
- **R2 (lock).** The failure that brings the count to 3 sets `locked_until = now + 15 minutes` and the count back to 0, and that request still gets the ordinary 401 (it was a wrong password); the next request gets 429.
- **R3 (while locked).** Any attempt before `locked_until`, with any password including the right one, gets 429 with the time left. It does not check the password, does not count, and does not extend the lock.
- **R4 (after).** The first attempt at or after `locked_until` clears it and is handled as a fresh attempt (count 0).
- **R5 (success).** A successful sign-in deletes the address's row (count back to 0).
- **R6 (one at a time).** The row is read with `SELECT … FOR UPDATE` (created first if missing, `INSERT … ON CONFLICT DO NOTHING`), so concurrent attempts for one address are counted one after another and no fourth attempt slips through.
- **R7 (both paths).** The API and the portal share the one count: two wrong passwords in the API and one in the portal lock the address.
- **R8 (others unaffected).** A lock on one address never affects another address or existing sessions.

## 7. Edge cases
- Differences in case or surrounding spaces count as the same address (`normalize_email`).
- An empty email in the API (allowed by its body type) is counted under the empty address.
- Someone can lock a colleague out for 15 minutes by guessing their email (accepted with "per account", A-22).
- A row left by failures that never reached 3 stays until the next success or lock; it holds no address.

## 8. Decisions and open questions
- D1 (A-22, Aditya Pothuri 2026-11-17). 3 failures, 15 minutes, per account, "Too many attempts" (429).
- D2 (design). Unknown addresses are counted (R1); the address is stored only as a hash.
- D3 (design). The request that makes the third failure gets 401, not 429 (R2).
- No open question is answered here.

## 9. Tests
New `tests/test_login_limit.py`, written before the code and skipped until the build; the skip is removed with Aditya's approval: R1 to R8 through both paths, including unknown addresses, the right password refused while locked, the lock ending (by moving `locked_until` into the past), success resetting the count, the shared count across the API and the portal, other addresses unaffected, and the portal's 403 and empty-field cases not counted. The root `conftest.py` gains an autouse fixture that empties `login_attempts` after each test (approved by Aditya 2026-11-17), so tests that use a wrong password on purpose cannot lock seed accounts for later tests. No existing test changes.

Build files: migration `0019`, `auth/models.py` (`LoginAttemptRow`), `auth/service.py`, `auth/web.py`, `api.py` (429 handler if needed), `web/routes.py`, `settings.py`, `conftest.py`; `portal.md` and `architecture.md` drop the known gap; `evidence/evidence_log.md` gains A-22.
