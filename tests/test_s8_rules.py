"""S-8 rules (docs/design/S-8.md §4 to §8), added by the build task. The acceptance test is in
tests/test_s8_upload.py; the scan acceptance tests are in tests/test_s15_security_scan.py."""
from __future__ import annotations

import io

import pytest
from docx import Document
from fastapi.testclient import TestClient
from sqlalchemy import select

from jobsboard.adapters.clamav import EICAR, FakeScanner
from jobsboard.adapters.context import fake_context
from jobsboard.api import app
from jobsboard.db.documents import DocumentRow
from jobsboard.db.engine import transaction
from jobsboard.documents import clean_filename
from jobsboard.orchestrator.models import WorkflowRunRow
from jobsboard.orchestrator.runner import run_inline

ALEX = "applicant.us@example.com"
SAM = "applicant.uk@example.com"
DOCX_TYPE = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


def _docx(text: str = "Java") -> bytes:
    buf = io.BytesIO()
    d = Document()
    d.add_paragraph(text)
    d.save(buf)
    return buf.getvalue()


@pytest.fixture
def env(sign_in, new_application, tmp_path, monkeypatch):
    monkeypatch.setenv("JOBSBOARD_STORAGE_DIR", str(tmp_path))
    _, application_id = new_application(ALEX)
    return {
        "app_id": application_id,
        "alex": sign_in(TestClient(app), ALEX),
        "recruiter": sign_in(TestClient(app)),
        "tmp": tmp_path,
    }


def _upload(env, content: bytes = b"", name: str = "resume.docx", kind: str = DOCX_TYPE, who: str = "alex"):
    return env[who].post(f"/applications/{env['app_id']}/documents",
                         files={"file": (name, content or _docx(), kind)})


def _process(env, scanner=None) -> None:
    ctx = fake_context(env["tmp"], scanner=scanner or FakeScanner.eicar_aware())
    for run in env["recruiter"].get(f"/applications/{env['app_id']}/workflow").json()["runs"]:
        if run["status"] == "running":
            run_inline(run["run_id"], ctx=ctx)


def _docs(env, who: str = "recruiter") -> list[dict]:
    return env[who].get(f"/applications/{env['app_id']}/documents").json()["documents"]


# --- the upload's checks, in S-8 §4's order ---------------------------------------------------


def test_signed_out_401_and_recruiter_403(env):
    assert TestClient(app).post(f"/applications/{env['app_id']}/documents").status_code == 401
    resp = _upload(env, who="recruiter")
    assert (resp.status_code, resp.json()) == (403, {"detail": {"error": "forbidden"}})


def test_unknown_or_someone_elses_application_is_404_before_422(env, sign_in):
    sam = sign_in(TestClient(app), SAM)
    for client, app_id in ((env["alex"], "no-such-application"), (sam, env["app_id"])):
        resp = client.post(f"/applications/{app_id}/documents")  # no file either
        assert resp.status_code == 404
        assert resp.json() == {"detail": {"error": "application_not_found", "application_id": app_id}}


def test_a_missing_file_field_is_fastapis_422(env):
    resp = env["alex"].post(f"/applications/{env['app_id']}/documents", data={"other": "x"})
    assert resp.status_code == 422
    assert isinstance(resp.json()["detail"], list)


def test_a_rejected_application_is_closed(env):
    assert env["recruiter"].post(f"/applications/{env['app_id']}/stage",
                                 json={"to_stage": "Rejected"}).status_code == 200
    resp = _upload(env)
    assert (resp.status_code, resp.json()) == (409, {"detail": {
        "error": "application_closed", "application_id": env["app_id"]}})


def test_at_most_five_documents(env):
    for _ in range(5):
        assert _upload(env).status_code == 202
    resp = _upload(env)
    assert (resp.status_code, resp.json()) == (409, {"detail": {
        "error": "too_many_documents", "application_id": env["app_id"], "max": 5}})


def test_too_large_is_413_and_stores_nothing(env, monkeypatch):
    monkeypatch.setenv("MAX_UPLOAD_MB", "1")
    resp = _upload(env, content=b"%PDF-" + b"x" * (1024 * 1024 - 4), name="big.pdf", kind="application/pdf")
    assert (resp.status_code, resp.json()) == (413, {"detail": {"error": "too_large", "max_bytes": 1048576}})
    assert _docs(env) == []
    assert _upload(env, content=b"%PDF-" + b"x" * (1024 * 1024 - 5), name="ok.pdf").status_code == 202


def test_storage_full_is_507(env, monkeypatch):
    monkeypatch.setenv("JOBSBOARD_STORAGE_MAX_BYTES", "100")
    resp = _upload(env, content=b"x" * 101, name="r.pdf")
    assert (resp.status_code, resp.json()) == (507, {"detail": {"error": "storage_full"}})
    assert _docs(env) == []


def test_accepted_upload_is_202_processing(env):
    resp = _upload(env)
    body = resp.json()
    assert (resp.status_code, body["status"], len(body["document_id"])) == (202, "processing", 32)
    assert "location" not in resp.headers


# --- filenames (S-8 §5) -----------------------------------------------------------------------


@pytest.mark.parametrize(
    ("given", "kept"),
    [("resume.docx", "resume.docx"), ("C:\\Users\\alex\\cv.pdf", "cv.pdf"), ("../../etc/passwd", "passwd"),
     ("re\x00su\x1fme.pdf", "resume.pdf"), ("", "upload"), ("dir/", "upload"), (None, "upload"),
     ("Lebenslauf_Müller.pdf", "Lebenslauf_Müller.pdf")],
)
def test_clean_filename(given, kept):
    assert clean_filename(given) == kept


def test_long_filenames_are_cut_to_255():
    assert len(clean_filename("a" * 300 + ".pdf")) == 255


# --- the list (S-8 §4, D2, D6, D7) ------------------------------------------------------------


def test_list_fields_and_status_through_the_workflow(env):
    _upload(env)
    (before,) = _docs(env)
    assert set(before) == {"document_id", "filename", "size", "sha256", "status", "refused_reason",
                           "refused_message", "scan_engine_version", "uploaded_at", "current"}
    assert (before["status"], before["current"], before["scan_engine_version"]) == ("processing", False, None)
    _process(env)
    (after,) = _docs(env)
    assert (after["status"], after["current"], after["refused_reason"]) == ("clean", True, None)
    assert after["scan_engine_version"] == FakeScanner.ENGINE
    assert after["uploaded_at"].endswith("+00:00") and len(after["sha256"]) == 64


def test_refusals_show_reason_and_message(env):
    _upload(env, content=EICAR, name="resume.pdf", kind="application/pdf")
    _upload(env, content=b"just some text", name="notes.txt", kind="text/plain")
    _process(env)
    got = {d["filename"]: (d["status"], d["refused_reason"], d["refused_message"]) for d in _docs(env)}
    assert got["resume.pdf"] == ("refused", "malware", "file refused: failed security scan")
    assert got["notes.txt"] == ("refused", "unsupported_type", "file refused: not a PDF, DOCX, JPEG or PNG file")


def test_an_empty_file_is_refused_as_empty(env):
    resp = env["alex"].post(f"/applications/{env['app_id']}/documents",
                            files={"file": ("empty.docx", b"", DOCX_TYPE)})
    assert resp.status_code == 202
    _process(env)
    (doc,) = _docs(env)
    assert (doc["status"], doc["refused_reason"], doc["refused_message"]) == (
        "refused", "empty", "file refused: the file is empty")


def test_a_run_that_fails_shows_failed(env):
    _upload(env)
    _process(env, scanner=FakeScanner.unreachable())
    (doc,) = _docs(env)
    assert doc["status"] == "failed"


def test_the_latest_clean_document_is_current(env):
    for text in ("first", "second"):
        _upload(env, content=_docx(text))
    _upload(env, content=EICAR, name="bad.pdf", kind="application/pdf")  # latest, but refused
    _process(env)
    docs = _docs(env)
    assert [d["current"] for d in docs] == [False, True, False]


def test_who_may_list(env, sign_in):
    _upload(env)
    assert len(_docs(env, "alex")) == 1  # the applicant
    assert len(_docs(env, "recruiter")) == 1  # any recruiter
    for email in (SAM, "manager.us@example.com"):
        resp = sign_in(TestClient(app), email).get(f"/applications/{env['app_id']}/documents")
        assert resp.status_code == 404


# --- download (S-8 §4, R2, R3) ----------------------------------------------------------------


def test_download_headers_and_bytes(env):
    original = _docx("Kubernetes")
    _upload(env, content=original, name="Lebenslauf Müller.docx")
    _process(env)
    (doc,) = _docs(env)
    resp = env["recruiter"].get(f"/documents/{doc['document_id']}/download")
    assert resp.status_code == 200 and resp.content == original
    assert resp.headers["content-type"] == DOCX_TYPE
    assert resp.headers["x-content-type-options"] == "nosniff"
    assert "filename*=UTF-8''Lebenslauf%20M%C3%BCller.docx" in resp.headers["content-disposition"]


def test_download_is_404_unless_clean_and_403_for_applicants(env):
    _upload(env)
    (doc,) = _docs(env)
    not_yet = env["recruiter"].get(f"/documents/{doc['document_id']}/download")
    assert (not_yet.status_code, not_yet.json()) == (404, {"detail": {
        "error": "document_not_found", "document_id": doc["document_id"]}})
    assert env["recruiter"].get("/documents/no-such-document/download").status_code == 404
    _process(env)
    assert env["alex"].get(f"/documents/{doc['document_id']}/download").status_code == 403


# --- workflow (D5) ----------------------------------------------------------------------------


def test_the_workflow_page_shows_document_runs(env):
    _upload(env)
    _process(env)
    runs = env["recruiter"].get(f"/applications/{env['app_id']}/workflow").json()["runs"]
    (run,) = [r for r in runs if r["workflow"] == "document"]
    assert run["status"] == "done"
    assert [s["step"] for s in run["steps"]] == [  # AG-4, AG-5, AG-6, AG-7
        "intake", "security_scan", "extraction", "compliance", "skill_extraction", "scoring", "explanation"]


def test_a_run_whose_document_is_erased_is_cancelled(env):
    document_id = _upload(env).json()["document_id"]
    with transaction() as s:
        s.delete(s.get(DocumentRow, document_id))
    runs = env["recruiter"].get(f"/applications/{env['app_id']}/workflow").json()["runs"]
    assert runs == []  # the document is gone, so its run is no longer listed for the application
    with transaction() as s:
        (run_id,) = s.execute(select(WorkflowRunRow.id).where(WorkflowRunRow.subject_id == document_id)).scalars()
    assert run_inline(run_id, ctx=fake_context(env["tmp"])) == "cancelled"  # Conductor R6
