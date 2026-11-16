"""S-17 rules (docs/design/S-17.md §4 to §7), added by the build task. The acceptance tests are in
tests/test_s17_offices.py and tests/test_s16_compliance.py (AC-26)."""
from __future__ import annotations

import importlib.util
import uuid
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

from conftest import acknowledged
from jobsboard.api import app
from jobsboard.compliance.jurisdiction import EEA_COUNTRIES, Jurisdiction, of_country, resolve
from jobsboard.compliance.notice import PROFILE_VERSION
from jobsboard.db.engine import transaction
from jobsboard.db.models import ApplicationRow

UK, EU, OTHER = Jurisdiction.UK, Jurisdiction.EU, Jurisdiction.OTHER
RECRUITER = "recruiter.us@example.com"
ALEX = "applicant.us@example.com"


# --- of_country and resolve (§4, D3) -----------------------------------------------------------


def test_there_are_30_eea_countries():
    assert len(EEA_COUNTRIES) == 30
    assert {"IS", "LI", "NO", "IE", "DE"} <= EEA_COUNTRIES and "GB" not in EEA_COUNTRIES


@pytest.mark.parametrize("code", sorted(EEA_COUNTRIES) + ["EL"])
def test_every_eea_code_is_eu(code):
    assert of_country(code) is EU


@pytest.mark.parametrize(("code", "expected"), [
    ("GB", UK), ("UK", UK), ("gb", UK), (" GB ", UK), ("JE", UK), ("GG", UK), ("IM", UK), ("GI", UK),
    ("ie", EU), ("US", OTHER), ("CH", OTHER), ("CA", OTHER), ("IN", OTHER),
    (None, EU), ("", EU), ("   ", EU), ("X", EU), ("USA", EU), ("12", EU), ("U5", EU),
])
def test_of_country(code, expected):
    assert of_country(code) is expected


@pytest.mark.parametrize(("applicant", "posting", "expected"), [
    ("US", "GB", UK),       # AC-28
    ("GB", "IE", EU),       # UK vs EU: the posting's
    ("IE", "GB", UK),
    ("GB", "US", UK),       # the stricter side
    ("NO", "US", EU),
    ("US", "US", OTHER),
    (None, "US", EU),       # AC-30
    ("US", None, EU),
    ("GB", "GB", UK),
])
def test_resolve(applicant, posting, expected):
    assert resolve(applicant, posting) is expected


def test_the_migrations_sql_rule_matches_the_python_rule():
    """Migration 0009 back-fills old rows with a SQL copy of of_country; it must agree."""
    path = Path(__file__).resolve().parents[1] / "src/jobsboard/db/migrations/versions/0009_jurisdiction.py"
    spec = importlib.util.spec_from_file_location("m0009", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    codes = sorted(EEA_COUNTRIES) + ["EL", "GB", "UK", "gb", " ie ", "JE", "US", "CH", "", "X", "USA", "12"]
    with transaction() as s:
        for code in codes + [None]:
            sql = module._of_country(":c")
            got = s.execute(text(f"SELECT {sql}"), {"c": code}).scalar_one()
            assert got == of_country(code).value, code


# --- the notice (§4, R3, R4, D5) ---------------------------------------------------------------


@pytest.fixture
def recruiter(sign_in) -> TestClient:
    return sign_in(TestClient(app), RECRUITER)


def _posting(recruiter, office_id: str) -> str:
    return recruiter.post("/postings", json={
        "title": f"S-17 rule {uuid.uuid4().hex[:6]}", "description": "x", "level": "Mid",
        "location": "anywhere", "office_id": office_id, "required_skills": ["Java"],
    }).json()["posting_id"]


def test_notice_contents_for_a_uk_posting(recruiter, sign_in):
    alex = sign_in(TestClient(app), ALEX)
    notice = alex.get(f"/postings/{_posting(recruiter, 'uk-lon')}/privacy-notice").json()
    assert notice["jurisdiction"] == "UK"
    assert notice["controller"] == {"legal_entity": "Example Group UK Limited", "office_name": "London",
                                    "contact_email": "privacy@example.com"}
    body = notice["text"]
    for expected in ("Example Group UK Limited", "privacy@example.com", "legitimate interests",
                     "UK International Data Transfer Agreement", "180 days after the posting closes",
                     "a recruiter makes every decision", "erased"):
        assert expected in body
    assert "AI service" not in body  # no LLM provider is allowed (Q-13)
    assert notice["notice_version"].startswith(PROFILE_VERSION + ":")


def test_notice_for_an_eu_posting_names_the_scc_and_other_has_no_transfer(recruiter, sign_in):
    alex = sign_in(TestClient(app), ALEX)
    dublin = alex.get(f"/postings/{_posting(recruiter, 'ie-dub')}/privacy-notice").json()
    assert dublin["jurisdiction"] == "EU" and "EU Standard Contractual Clauses" in dublin["text"]
    us = alex.get(f"/postings/{_posting(recruiter, 'us-nyc')}/privacy-notice").json()
    assert us["jurisdiction"] == "OTHER" and "Transfers: None" in us["text"]


def test_notice_for_unknown_signed_out_and_closed_postings(recruiter, sign_in):
    alex = sign_in(TestClient(app), ALEX)
    missing = alex.get("/postings/no-such-posting/privacy-notice")
    assert (missing.status_code, missing.json()["detail"]["error"]) == (404, "posting_not_found")
    posting_id = _posting(recruiter, "uk-lon")
    assert TestClient(app).get(f"/postings/{posting_id}/privacy-notice").status_code == 401
    recruiter.post(f"/postings/{posting_id}/close")
    assert alex.get(f"/postings/{posting_id}/privacy-notice").status_code == 200


def test_the_notice_version_changes_when_the_notice_does(recruiter, sign_in, monkeypatch):
    alex = sign_in(TestClient(app), ALEX)
    posting_id = _posting(recruiter, "uk-lon")
    old = acknowledged(alex, posting_id)
    monkeypatch.setenv("PRIVACY_CONTACT_EMAIL", "dpo@example.com")
    resp = alex.post(f"/postings/{posting_id}/applications", json=old)
    assert resp.status_code == 422
    detail = resp.json()["detail"]
    assert detail["error"] == "notice_not_acknowledged"
    assert detail["notice"]["notice_version"] != old["notice_version"]
    assert detail["notice"]["controller"]["contact_email"] == "dpo@example.com"


# --- applying (§4 order, R3) -------------------------------------------------------------------


@pytest.mark.parametrize("body", [
    {}, {"notice_acknowledged": False}, {"notice_acknowledged": "true"}, {"notice_acknowledged": 1},
    {"notice_acknowledged": True}, {"notice_acknowledged": True, "notice_version": "2026-11-15:wrong"},
])
def test_anything_but_a_true_acknowledgement_of_the_current_version_is_refused(recruiter, sign_in, body):
    alex = sign_in(TestClient(app), ALEX)
    posting_id = _posting(recruiter, "uk-lon")
    if body.get("notice_acknowledged") == "true":
        body = {**body, "notice_version": acknowledged(alex, posting_id)["notice_version"]}
    resp = alex.post(f"/postings/{posting_id}/applications", json=body)
    assert (resp.status_code, resp.json()["detail"]["error"]) == (422, "notice_not_acknowledged")
    assert resp.json()["detail"]["posting_id"] == posting_id


def test_the_notice_is_checked_after_404_and_before_already_applied_and_closed(recruiter, sign_in):
    alex = sign_in(TestClient(app), ALEX)
    assert alex.post("/postings/no-such-posting/applications").status_code == 404
    posting_id = _posting(recruiter, "us-nyc")
    assert alex.post(f"/postings/{posting_id}/applications", json=acknowledged(alex, posting_id)).status_code == 201
    recruiter.post(f"/postings/{posting_id}/close")
    again = alex.post(f"/postings/{posting_id}/applications")  # applied, closed, and no acknowledgement
    assert again.json()["detail"]["error"] == "notice_not_acknowledged"


def test_the_frozen_columns_are_written_once(recruiter, sign_in):
    alex = sign_in(TestClient(app), ALEX)
    posting_id = _posting(recruiter, "uk-lon")
    ack = acknowledged(alex, posting_id)
    application_id = alex.post(f"/postings/{posting_id}/applications", json=ack).json()["application_id"]
    with transaction() as s:
        row = s.get(ApplicationRow, application_id)
        assert (row.jurisdiction, row.compliance_profile_version, row.notice_version, row.lawful_basis) == (
            "UK", PROFILE_VERSION, ack["notice_version"], "legitimate_interests")
        assert row.notice_ack_at is not None
    assert recruiter.get(f"/applications/{application_id}").json()["jurisdiction"] == "UK"


def test_store_made_applications_get_their_jurisdiction_from_the_offices(recruiter):
    from jobsboard.auth.admin import get_user_by_email
    from jobsboard.db.stores import SqlApplicationStore

    posting_id = _posting(recruiter, "us-nyc")  # a US posting, a UK applicant, straight through the store
    with transaction() as s:
        application_id = SqlApplicationStore(s).create(
            posting_id, get_user_by_email(s, "applicant.uk@example.com").id).application_id
    with transaction() as s:
        row = s.get(ApplicationRow, application_id)
        assert row.jurisdiction == "UK" and row.notice_ack_at is None
