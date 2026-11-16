"""Contract tests for AG-9 Sweeper (docs/design/AG-9.md §6, §7), written in the design step before
any erasure code existed. Not built yet, so the whole module is skipped with a reason naming AG-9.
Do not delete or weaken these tests; remove the skip only when Sweeper is built, with Aditya's
approval. Requests are made through S-9's endpoint, as designed."""
from __future__ import annotations

import io

import pytest
from fastapi.testclient import TestClient

DOCX_TYPE = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


def _resume(*lines: str) -> bytes:
    from docx import Document

    d = Document()
    for line in lines:
        d.add_paragraph(line)
    buf = io.BytesIO()
    d.save(buf)
    return buf.getvalue()


@pytest.fixture
def erasable(sign_in, tmp_path, monkeypatch):
    """`erasable(email, office_id, lines, upload=True, run=True)` -> dict with an application,
    optionally a resume run through the document workflow, and an erasure request."""
    from conftest import acknowledged
    from jobsboard.adapters.clamav import FakeScanner
    from jobsboard.adapters.context import fake_context
    from jobsboard.api import app
    from jobsboard.orchestrator.runner import run_inline

    monkeypatch.setenv("JOBSBOARD_STORAGE_DIR", str(tmp_path))
    ctx = fake_context(tmp_path, scanner=FakeScanner.clean())

    def _make(email="applicant.us@example.com", office_id="us-nyc", lines=("Skills: Java",), upload=True,
              run=True) -> dict:
        recruiter = sign_in(TestClient(app))
        posting_id = recruiter.post("/postings", json={
            "title": "Sweeper check", "description": "x", "level": "Mid", "location": "x",
            "office_id": office_id, "required_skills": ["Java"]}).json()["posting_id"]
        applicant = sign_in(TestClient(app), email)
        application_id = applicant.post(f"/postings/{posting_id}/applications",
                                        json=acknowledged(applicant, posting_id)).json()["application_id"]
        doc_run_id = None
        if upload:
            applicant.post(f"/applications/{application_id}/documents",
                           files={"file": ("resume.docx", _resume(*lines), DOCX_TYPE)})
            doc_run_id = recruiter.get(f"/applications/{application_id}/workflow").json()["runs"][-1]["run_id"]
            if run:
                run_inline(doc_run_id, ctx=ctx)
        request_id = applicant.post(f"/applications/{application_id}/erasure").json()["request_id"]
        return {"application_id": application_id, "request_id": request_id, "doc_run_id": doc_run_id,
                "ctx": ctx, "applicant": applicant, "storage_dir": tmp_path}
    return _make


def _sweep(request_id: str, ctx):
    from jobsboard.agents.erasure import ErasureAgent, ErasureInput

    return ErasureAgent().run(ErasureInput(request_id=request_id), ctx)


def _audit_rows(request_id: str) -> list[dict]:
    from sqlalchemy import text

    from jobsboard.db.engine import transaction

    with transaction() as s:
        return [dict(r) for r in s.execute(text("SELECT * FROM erasure_audit WHERE request_id = :r"),
                                           {"r": request_id}).mappings()]


def _run_status(run_id: str) -> str | None:
    from jobsboard.db.engine import transaction
    from jobsboard.orchestrator.models import WorkflowRunRow

    with transaction() as s:
        run = s.get(WorkflowRunRow, run_id)
        return None if run is None else run.status


# --- R1, R4, R7 ---------------------------------------------------------------------------------


def test_deletes_rows_and_objects_and_reports_counts(erasable):
    given = erasable()
    result = _sweep(given["request_id"], given["ctx"])
    assert result.status.value == "ok"
    report = result.output
    assert report.request_id == given["request_id"] and report.jurisdiction == "OTHER"
    assert report.objects_deleted >= 1  # the clean/ copy at least
    assert report.rows_deleted >= 2  # the application and its document at least
    assert report.seconds_taken >= 0
    assert _run_status(given["doc_run_id"]) is None  # the document run went with it
    (audit,) = _audit_rows(given["request_id"])
    assert (audit["rows_deleted"], audit["objects_deleted"]) == (report.rows_deleted, report.objects_deleted)
    shown = given["applicant"].get(f"/erasure-requests/{given['request_id']}").json()
    assert shown["status"] == "done"


def test_a_storage_error_is_retried_and_the_request_stays_pending(erasable):
    from dataclasses import replace

    from jobsboard.adapters.storage import StorageError

    given = erasable()

    class BrokenStorage:
        def __getattr__(self, name):
            return getattr(given["ctx"].storage, name)

        def delete_prefix(self, prefix: str) -> int:
            raise StorageError("disk unavailable")

    result = _sweep(given["request_id"], replace(given["ctx"], storage=BrokenStorage()))
    assert (result.status.value, result.reason) == ("retry", "storage error: StorageError")
    assert _audit_rows(given["request_id"]) == []
    assert given["applicant"].get(f"/erasure-requests/{given['request_id']}").json()["status"] == "pending"


def test_no_storage_configured_is_retried(erasable):
    from jobsboard.agents.base import AgentContext

    given = erasable()
    result = _sweep(given["request_id"], AgentContext())
    assert (result.status.value, result.reason) == ("retry", "no storage configured")


# --- R3 -----------------------------------------------------------------------------------------


def test_a_run_paused_for_review_is_cancelled_then_deleted(erasable):
    given = erasable("applicant.uk@example.com", "uk-lon", ("Skills: Java", "Health: I have type 1 diabetes."))
    assert _run_status(given["doc_run_id"]) == "cancelled"  # cancelled by the request itself
    assert _sweep(given["request_id"], given["ctx"]).status.value == "ok"
    assert _run_status(given["doc_run_id"]) is None


def test_a_file_not_yet_scanned_is_deleted(erasable):
    given = erasable(run=False)  # still in uploads/
    report = _sweep(given["request_id"], given["ctx"]).output
    assert report.objects_deleted == 1
    assert not any((given["storage_dir"] / "uploads" / given["application_id"]).glob("*"))


def test_an_application_with_no_documents_gets_one_record(erasable):
    given = erasable(upload=False)
    report = _sweep(given["request_id"], given["ctx"]).output
    # The application and, since S-5, its two notification events (applied, new_application);
    # their notification runs have not run, so no notification rows exist yet (AG-9 R7 counts all).
    assert report.objects_deleted == 0 and report.rows_deleted == 3
    assert len(_audit_rows(given["request_id"])) == 1


# --- R5 idempotent ------------------------------------------------------------------------------


def test_a_second_run_touches_nothing_and_keeps_one_record(erasable):
    given = erasable()
    first = _sweep(given["request_id"], given["ctx"]).output
    again = _sweep(given["request_id"], given["ctx"])
    assert again.status.value == "ok"
    assert (again.output.rows_deleted, again.output.objects_deleted) == (first.rows_deleted, first.objects_deleted)
    assert len(_audit_rows(given["request_id"])) == 1


# --- R4 privacy ---------------------------------------------------------------------------------


def test_the_record_and_the_logs_hold_no_personal_data(erasable, caplog):
    given = erasable("applicant.ie@example.com", "ie-dub")
    with caplog.at_level("DEBUG"):
        _sweep(given["request_id"], given["ctx"])
    (audit,) = _audit_rows(given["request_id"])
    record = " ".join(str(v) for v in audit.values())
    assert audit["jurisdiction"] == "EU" and audit["legal_entity"] == "Example Group Ireland Limited"
    for personal in ("applicant.ie@example.com", "Jordan", given["application_id"], "resume.docx"):
        assert personal not in record and personal not in caplog.text
    assert str(given["storage_dir"]) not in caplog.text
