"""Sign-in attempt limit (docs/design/login-limit.md R1–R8, A-22): 3 failures in a row for one
address lock it for 15 minutes, in the API and the portal alike.

Written in the design step, before the code. Skipped until the build; remove the skip only then,
with Aditya's approval. The root conftest empties login_attempts after each test.
"""
from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient
from test_portal import page, submit

from conftest import TEST_PASSWORD

APPLICANT = "applicant.us@example.com"


@pytest.fixture
def client():
    from jobsboard.api import app

    return TestClient(app)


def api_login(c: TestClient, email: str, password: str):
    return c.post("/auth/login", json={"email": email, "password": password})


def portal_login(c: TestClient, email: str, password: str):
    return submit(c, page(c.get("/login")).form("/login"), follow=False, email=email, password=password)


def _lock(c: TestClient, email: str = APPLICANT) -> None:
    for _ in range(3):
        assert api_login(c, email, "wrong").status_code == 401


def _expire(email: str) -> None:
    import hashlib

    from sqlalchemy import text

    from jobsboard.db.engine import transaction

    key = hashlib.sha256(email.strip().lower().encode()).hexdigest()
    with transaction() as s:
        s.execute(text("UPDATE login_attempts SET locked_until = :t WHERE email_key = :k"),
                  {"t": datetime.now(UTC) - timedelta(seconds=1), "k": key})


# --- R1, R2, R3 ---------------------------------------------------------------------------------


def test_the_third_failure_is_401_and_the_next_attempt_is_429(client):
    _lock(client)
    resp = api_login(client, APPLICANT, TEST_PASSWORD)  # the right password
    assert resp.status_code == 429
    body = resp.json()["detail"]
    assert body["error"] == "too_many_attempts" and 1 <= body["retry_after_seconds"] <= 15 * 60
    assert resp.headers["retry-after"] == str(body["retry_after_seconds"])
    assert "set-cookie" not in resp.headers


def test_two_failures_do_not_lock(client):
    for _ in range(2):
        api_login(client, APPLICANT, "wrong")
    assert api_login(client, APPLICANT, TEST_PASSWORD).status_code == 200


def test_attempts_while_locked_do_not_extend_it(client):
    _lock(client)
    first = api_login(client, APPLICANT, "wrong").json()["detail"]["retry_after_seconds"]
    for _ in range(3):
        api_login(client, APPLICANT, "wrong")
    assert api_login(client, APPLICANT, "wrong").json()["detail"]["retry_after_seconds"] <= first


def test_unknown_addresses_are_locked_the_same_way(client):
    nobody = f"nobody-{uuid.uuid4().hex[:8]}@example.com"
    _lock(client, nobody)
    resp = api_login(client, nobody, "anything")
    assert resp.status_code == 429 and resp.json()["detail"]["error"] == "too_many_attempts"


def test_case_and_spaces_count_as_the_same_address(client):
    for email in (APPLICANT, APPLICANT.upper(), f"  {APPLICANT} "):
        api_login(client, email, "wrong")
    assert api_login(client, APPLICANT, TEST_PASSWORD).status_code == 429


def test_only_a_hash_of_the_address_is_stored(client):
    from sqlalchemy import text

    from jobsboard.db.engine import transaction

    _lock(client)
    with transaction() as s:
        keys = s.execute(text("SELECT email_key FROM login_attempts")).scalars().all()
    assert keys and all(len(k) == 64 and "@" not in k for k in keys)


# --- R4, R5 -------------------------------------------------------------------------------------


def test_the_lock_ends_and_counting_starts_again(client):
    _lock(client)
    _expire(APPLICANT)
    assert api_login(client, APPLICANT, "wrong").status_code == 401  # a fresh count: 1
    assert api_login(client, APPLICANT, TEST_PASSWORD).status_code == 200


def test_success_resets_the_count(client):
    for _ in range(2):
        api_login(client, APPLICANT, "wrong")
    assert api_login(client, APPLICANT, TEST_PASSWORD).status_code == 200
    for _ in range(2):
        api_login(client, APPLICANT, "wrong")
    assert api_login(client, APPLICANT, TEST_PASSWORD).status_code == 200


# --- R7, R8 -------------------------------------------------------------------------------------


def test_the_portal_and_the_api_share_the_count(client):
    api_login(client, APPLICANT, "wrong")
    api_login(client, APPLICANT, "wrong")
    assert portal_login(client, APPLICANT, "wrong").status_code == 401
    resp = portal_login(client, APPLICANT, TEST_PASSWORD)
    assert resp.status_code == 429 and 1 <= int(resp.headers["retry-after"]) <= 15 * 60
    text = page(resp).text
    assert "Too many attempts. Try again in 15 minutes." in text
    assert "jobsboard_session" not in client.cookies


def test_the_portal_says_1_minute(client):
    _lock(client)
    from sqlalchemy import text

    from jobsboard.db.engine import transaction

    with transaction() as s:
        s.execute(text("UPDATE login_attempts SET locked_until = :t"),
                  {"t": datetime.now(UTC) + timedelta(seconds=30)})
    assert "Try again in 1 minute." in page(portal_login(client, APPLICANT, "wrong")).text


def test_other_addresses_and_sessions_are_unaffected(client, sign_in):
    from jobsboard.api import app

    signed_in = sign_in(TestClient(app), APPLICANT)
    _lock(client)
    assert signed_in.get("/me/applications").status_code == 200  # an existing session keeps working
    assert api_login(client, "applicant.uk@example.com", TEST_PASSWORD).status_code == 200


def test_the_portals_own_refusals_are_not_counted(client):
    for password in ("", "   ", ""):
        assert portal_login(client, APPLICANT, password).status_code == 401  # empty: not checked or counted
    assert portal_login(client, "   ", "wrong").status_code == 401
    form = page(client.get("/login")).form("/login")
    client.cookies.clear()
    for _ in range(3):
        assert submit(client, form, email=APPLICANT, password="wrong").status_code == 403  # login CSRF
    assert api_login(client, APPLICANT, TEST_PASSWORD).status_code == 200


def test_a_malformed_api_body_is_not_counted(client):
    for _ in range(3):
        assert client.post("/auth/login", json={"email": APPLICANT}).status_code == 422
    assert api_login(client, APPLICANT, TEST_PASSWORD).status_code == 200


# --- R6 -----------------------------------------------------------------------------------------


def test_concurrent_failures_are_counted_one_by_one():
    from concurrent.futures import ThreadPoolExecutor

    from jobsboard.api import app

    def attempt(_: int) -> int:
        return api_login(TestClient(app), APPLICANT, "wrong").status_code

    with ThreadPoolExecutor(max_workers=6) as pool:
        codes = list(pool.map(attempt, range(6)))
    assert codes.count(401) == 3 and codes.count(429) == 3
