"""Sign-in, roles, sessions and seed data (plan v2 Phase 0 step 5). Infrastructure tests,
not AC tests. The seeded accounts' password in the test database is conftest.TEST_PASSWORD."""
from __future__ import annotations

import hashlib
import uuid
from datetime import timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select

from conftest import RECRUITER, TEST_PASSWORD
from jobsboard import settings
from jobsboard.api import app
from jobsboard.auth.admin import (
    AdminError,
    add_user,
    get_user_by_email,
    move_office,
    upsert_office,
)
from jobsboard.auth.models import OfficeRow, Role, SessionRow, UserRow
from jobsboard.auth.passwords import WeakPassword, verify_password
from jobsboard.auth.service import utcnow
from jobsboard.db.engine import transaction
from jobsboard.seed import OFFICES, USERS, seed

APPLICANT = "applicant.us@example.com"


def _login(client: TestClient, email: str, password: str = TEST_PASSWORD):
    return client.post("/auth/login", json={"email": email, "password": password})


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


# --- signing in and out --------------------------------------------------------------------


def test_sign_in_sets_an_http_only_session_cookie(client):
    resp = _login(client, RECRUITER)

    assert resp.status_code == 200
    assert resp.json()["role"] == "recruiter"
    assert resp.json()["office_id"] == "us-nyc"
    cookie = resp.headers["set-cookie"]
    assert cookie.startswith(f"{settings.SESSION_COOKIE_NAME}=")
    assert "HttpOnly" in cookie
    assert "samesite=lax" in cookie.lower()
    assert client.get("/auth/me").json()["email"] == RECRUITER


def test_email_matches_regardless_of_case_and_spaces(client):
    assert _login(client, "  Recruiter.US@Example.com ").status_code == 200


def test_wrong_password_and_unknown_email_get_the_same_answer(client):
    wrong_password = _login(client, RECRUITER, "not-the-password")
    unknown_email = _login(client, f"nobody-{uuid.uuid4().hex}@example.com")

    assert wrong_password.status_code == unknown_email.status_code == 401
    assert wrong_password.json() == unknown_email.json() == {"detail": {"error": "invalid_credentials"}}
    assert "set-cookie" not in wrong_password.headers


def test_sign_out_ends_the_session(client):
    _login(client, RECRUITER)
    token = client.cookies.get(settings.SESSION_COOKIE_NAME)

    assert client.post("/auth/logout").status_code == 204
    client.cookies.set(settings.SESSION_COOKIE_NAME, token)  # replaying the old cookie
    assert client.get("/auth/me").status_code == 401


def test_an_expired_session_is_refused_and_removed(client):
    _login(client, RECRUITER)
    token_hash = hashlib.sha256(client.cookies.get(settings.SESSION_COOKIE_NAME).encode()).hexdigest()
    with transaction() as s:
        s.get(SessionRow, token_hash).expires_at = utcnow() - timedelta(seconds=1)

    assert client.get("/auth/me").status_code == 401
    with transaction() as s:
        assert s.get(SessionRow, token_hash) is None


def test_the_database_holds_only_a_hash_of_the_cookie(client):
    _login(client, RECRUITER)
    token = client.cookies.get(settings.SESSION_COOKIE_NAME)
    with transaction() as s:
        stored = s.execute(select(SessionRow.token_hash)).scalars().all()
    assert token not in stored
    assert all(len(h) == 64 for h in stored)


def test_a_made_up_cookie_is_refused(client):
    client.cookies.set(settings.SESSION_COOKIE_NAME, "made-up-token")
    assert client.get("/auth/me").json() == {"detail": {"error": "not_signed_in"}}


# --- roles --------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("method", "path", "body"),
    [
        ("post", "/applications/{app_id}/stage", {"to_stage": "Screened"}),
        ("get", "/postings/{posting_id}/pipeline", None),
        ("get", "/applications/{app_id}/workflow", None),
    ],
)
def test_recruiter_only_endpoints(client, method, path, body):
    posting_id = f"posting-{uuid.uuid4().hex}"
    app_id = client.post(f"/postings/{posting_id}/applications", json={"applicant_id": "a1"}).json()[
        "application_id"
    ]  # creating an application stays open until S-7
    url = path.format(app_id=app_id, posting_id=posting_id)

    def call():
        return getattr(client, method)(url, **({"json": body} if body else {}))

    signed_out = call()
    assert signed_out.status_code == 401
    assert signed_out.json() == {"detail": {"error": "not_signed_in"}}

    for email in (APPLICANT, "manager.us@example.com"):
        _login(client, email)
        forbidden = call()
        assert forbidden.status_code == 403
        assert forbidden.json() == {"detail": {"error": "forbidden"}}

    _login(client, RECRUITER)
    assert call().status_code == 200


def test_a_refused_stage_move_changes_nothing(client):
    posting_id = f"posting-{uuid.uuid4().hex}"
    app_id = client.post(f"/postings/{posting_id}/applications", json={"applicant_id": "a1"}).json()[
        "application_id"
    ]
    _login(client, APPLICANT)
    client.post(f"/applications/{app_id}/stage", json={"to_stage": "Screened"})

    _login(client, RECRUITER)
    stages = client.get(f"/postings/{posting_id}/pipeline").json()["stages"]
    assert app_id in stages["Applied"]


# --- passwords ------------------------------------------------------------------------------


def test_passwords_are_stored_only_as_argon2_hashes():
    with transaction() as s:
        user = get_user_by_email(s, RECRUITER)
        assert user.password_hash.startswith("$argon2id$")
        assert TEST_PASSWORD not in user.password_hash
        assert verify_password(user.password_hash, TEST_PASSWORD)


def test_short_passwords_are_refused():
    with transaction() as s, pytest.raises(WeakPassword):
        add_user(s, f"short-{uuid.uuid4().hex}@example.com", "Short", Role.APPLICANT, "us-nyc", "short")


# --- seed data and HR admin -----------------------------------------------------------------


def test_seed_creates_offices_and_users_and_a_second_run_changes_nothing():
    with transaction() as s:
        report = seed(s, TEST_PASSWORD)  # the session fixture already seeded once
    assert (report.offices_created, report.users_created, report.users_updated) == (0, 0, 0)

    with transaction() as s:
        offices = {o.id: (o.country, o.legal_entity, o.transfer_basis) for o in s.execute(select(OfficeRow)).scalars()}
        for office_id, _name, country, entity in OFFICES:
            assert offices[office_id] == (country, entity, None)  # transfer basis waits on Q-11
        for email, _name, role, office, _manager in USERS:
            user = get_user_by_email(s, email)
            assert (user.role, user.office_id) == (role.value, office)


def test_seeded_applicant_has_a_manager_link():
    with transaction() as s:
        applicant = get_user_by_email(s, APPLICANT)
        manager = get_user_by_email(s, "manager.us@example.com")
        assert applicant.manager_id == manager.id  # S-5 / AC-10 needs this link


def test_an_office_may_have_no_country():
    office_id = f"x-{uuid.uuid4().hex[:8]}"
    with transaction() as s:
        upsert_office(s, office_id, "Remote", None, "Example Group Inc.")  # AC-30
        user = add_user(s, f"remote-{uuid.uuid4().hex}@example.com", "Remote Worker",
                        Role.APPLICANT, office_id, TEST_PASSWORD)
        assert s.get(OfficeRow, office_id).country is None
        assert user.office_id == office_id


def test_hr_can_move_an_employee_to_another_office():
    email = f"mover-{uuid.uuid4().hex}@example.com"
    with transaction() as s:
        add_user(s, email, "Mover", Role.APPLICANT, "uk-lon", TEST_PASSWORD)
    with transaction() as s:
        move_office(s, email, "us-nyc")
    with transaction() as s:
        assert get_user_by_email(s, email).office_id == "us-nyc"


def test_hr_admin_refuses_duplicates_and_unknown_offices():
    with transaction() as s, pytest.raises(AdminError):
        add_user(s, RECRUITER, "Again", Role.RECRUITER, "us-nyc", TEST_PASSWORD)
    with transaction() as s, pytest.raises(AdminError):
        add_user(s, f"n-{uuid.uuid4().hex}@example.com", "N", Role.APPLICANT, "no-such-office", TEST_PASSWORD)
    with transaction() as s:
        assert s.execute(select(UserRow).where(UserRow.email == RECRUITER)).scalars().all() != []
