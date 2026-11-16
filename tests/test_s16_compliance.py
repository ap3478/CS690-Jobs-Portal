"""Acceptance tests for S-16, compliance (docs/design/AG-4.md for AC-24, AC-25; S-17.md for AC-26;
AG-5 Scout for AC-27).

Written from AC-24 to AC-27 in backlog/backlog.md before any of this code existed. Not built yet,
so each test is skipped with a reason naming its AC. Do not delete or weaken these tests; remove a
skip only when what it names is built.
"""
from __future__ import annotations

import io
import uuid

import pytest

RECRUITER = "recruiter.us@example.com"
DOCX_TYPE = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


def _resume(name: str, email: str) -> bytes:
    """A resume with an email, a phone number, a date of birth and a health condition (AC-24)."""
    from docx import Document

    d = Document()
    for line in (name, f"Email: {email}", "Phone: +44 20 7946 0958", "Date of birth: 3 March 1990",
                 "Health: I have type 1 diabetes.", "Skills: Java, SQL, Kubernetes"):
        d.add_paragraph(line)
    buf = io.BytesIO()
    d.save(buf)
    return buf.getvalue()


def _setup(sign_in, tmp_path, monkeypatch, applicant_email: str, office_id: str):
    """A posting in `office_id`, an application to it with the notice acknowledged, and the
    applicant's resume uploaded. Returns (recruiter client, application_id, document_id, ctx)."""
    from fastapi.testclient import TestClient

    from jobsboard.adapters.clamav import FakeScanner
    from jobsboard.adapters.context import fake_context
    from jobsboard.api import app

    monkeypatch.setenv("JOBSBOARD_STORAGE_DIR", str(tmp_path))
    recruiter = sign_in(TestClient(app), RECRUITER)
    posting_id = recruiter.post("/postings", json={
        "title": f"S-16 check {uuid.uuid4().hex[:6]}", "description": "x", "level": "Mid",
        "location": "anywhere", "office_id": office_id, "required_skills": ["Java"],
    }).json()["posting_id"]
    applicant = sign_in(TestClient(app), applicant_email)
    notice = applicant.get(f"/postings/{posting_id}/privacy-notice").json()
    application_id = applicant.post(f"/postings/{posting_id}/applications", json={
        "notice_acknowledged": True, "notice_version": notice["notice_version"]}).json()["application_id"]
    me = applicant.get("/auth/me").json()
    document_id = applicant.post(f"/applications/{application_id}/documents", files={
        "file": ("resume.docx", _resume(me["display_name"], applicant_email), DOCX_TYPE)}).json()["document_id"]
    return recruiter, application_id, document_id, fake_context(tmp_path, scanner=FakeScanner.eicar_aware())


def _run_compliance(recruiter, application_id: str, ctx) -> dict:
    """Run the document workflow inline and return its run from the workflow page."""
    from jobsboard.orchestrator.runner import run_inline

    runs = [r for r in recruiter.get(f"/applications/{application_id}/workflow").json()["runs"]
            if r["workflow"] == "document"]
    run_inline(runs[0]["run_id"], ctx=ctx)
    return next(r for r in recruiter.get(f"/applications/{application_id}/workflow").json()["runs"]
                if r["run_id"] == runs[0]["run_id"])


def _redacted_text_and_findings(document_id: str) -> tuple[str, list[tuple[str, str]]]:
    from sqlalchemy import text

    from jobsboard.db.engine import transaction

    with transaction() as s:
        redacted = s.execute(text("SELECT redacted_text FROM documents WHERE id = :d"), {"d": document_id}).scalar_one()
        findings = s.execute(text("SELECT kind, action FROM compliance_findings WHERE document_id = :d"),
                             {"d": document_id}).all()
    return redacted, [tuple(f) for f in findings]


# AC-24: Given a UK-office employee applies to a UK posting with a resume containing their email,
# phone number, date of birth, and a health condition, When the compliance step runs, Then the text
# used for skill extraction contains none of the four, the findings list `date_of_birth` and
# `health` by kind only (no values), and the application is held for review.
@pytest.mark.skip(reason="AC-24: Warden (AG-4) and S-17 not built yet")
def test_ac24_uk_identifiers_and_health_redacted_and_held(sign_in, tmp_path, monkeypatch):
    recruiter, application_id, document_id, ctx = _setup(sign_in, tmp_path, monkeypatch,
                                                         "applicant.uk@example.com", "uk-lon")
    run = _run_compliance(recruiter, application_id, ctx)
    redacted, findings = _redacted_text_and_findings(document_id)

    for value in ("applicant.uk@example.com", "7946 0958", "3 March 1990", "diabetes"):
        assert value not in redacted
    kinds = {kind for kind, _ in findings}
    assert {"date_of_birth", "health"} <= kinds
    assert (run["status"], run["current_step"]) == ("paused", "compliance")


# AC-25: Given a US-office employee applies to a US posting with the same resume, When the
# compliance step runs, Then the text used for skill extraction contains no email, phone number or
# date of birth, a `health` finding is recorded, and the application is not held for review.
@pytest.mark.skip(reason="AC-25: Warden (AG-4) and S-17 not built yet")
def test_ac25_us_identifiers_redacted_health_flagged_only(sign_in, tmp_path, monkeypatch):
    recruiter, application_id, document_id, ctx = _setup(sign_in, tmp_path, monkeypatch,
                                                         "applicant.us@example.com", "us-nyc")
    run = _run_compliance(recruiter, application_id, ctx)
    redacted, findings = _redacted_text_and_findings(document_id)

    for value in ("applicant.us@example.com", "7946 0958", "3 March 1990"):
        assert value not in redacted
    assert "health" in {kind for kind, _ in findings}
    assert run["status"] != "paused"


# AC-26: Given an employee has not acknowledged the privacy notice, When they try to submit an
# application, Then the application is not submitted and the applicant is shown the notice to
# acknowledge.
@pytest.mark.skip(reason="AC-26: S-17 not built yet")
def test_ac26_no_notice_not_submitted(sign_in):
    from fastapi.testclient import TestClient

    from jobsboard.api import app

    recruiter = sign_in(TestClient(app), RECRUITER)
    posting_id = recruiter.post("/postings", json={
        "title": "Notice check", "description": "x", "level": "Mid", "location": "London",
        "office_id": "uk-lon", "required_skills": ["Java"],
    }).json()["posting_id"]
    applicant = sign_in(TestClient(app), "applicant.uk@example.com")

    resp = applicant.post(f"/postings/{posting_id}/applications", json={})
    assert resp.status_code == 422
    detail = resp.json()["detail"]
    assert detail["error"] == "notice_not_acknowledged"
    assert detail["notice"]["controller"]["legal_entity"] == "Example Group UK Limited"
    assert detail["notice"]["text"]
    mine = applicant.get("/me/applications").json()["applications"]
    assert posting_id not in [a["posting_id"] for a in mine]


# AC-27: Given a UK applicant's application and no LLM provider marked `uk_eu_approved`, When skill
# extraction runs, Then the LLM client is not called and the application's skills are recorded with
# source "rules".
@pytest.mark.skip(reason="AC-27: needs Scout (AG-5) as well as Warden (AG-4) and S-17")
def test_ac27_uk_no_approved_llm_uses_rules(sign_in, tmp_path, monkeypatch):
    from sqlalchemy import text

    from jobsboard.adapters.llm import ScriptedLLM
    from jobsboard.db.engine import transaction

    recruiter, application_id, document_id, ctx = _setup(sign_in, tmp_path, monkeypatch,
                                                         "applicant.uk@example.com", "uk-lon")
    llm = ScriptedLLM()  # no replies queued: any call fails the test
    ctx = ctx.__class__(storage=ctx.storage, scanner=ctx.scanner, llm=llm)
    run = _run_compliance(recruiter, application_id, ctx)
    if run["status"] == "paused":  # the health line holds UK applications for review (A-17)
        from jobsboard.orchestrator.runner import approve, run_inline

        approve(run["run_id"], reviewer="recruiter-test")
        run_inline(run["run_id"], ctx=ctx)

    assert llm.requests == []
    with transaction() as s:
        sources = s.execute(text("SELECT DISTINCT source FROM application_skills WHERE application_id = :a"),
                            {"a": application_id}).scalars().all()
    assert sources == ["rules"]
