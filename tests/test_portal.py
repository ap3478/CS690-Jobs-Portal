"""Acceptance checks for the portal, UI-1 to UI-12 (docs/design/portal.md §9).

Written in the design step, before any portal code existed. Not built yet, so every test is skipped
with a reason. Do not delete or weaken them; remove the skip only when the portal is built, with
Aditya's approval. Pages are read with the standard library's html.parser and driven through the
forms they contain, with the form's own csrf_token, as a browser would.
"""
from __future__ import annotations

import io
import uuid
from html.parser import HTMLParser
from urllib.parse import parse_qs, urlsplit

import pytest
from fastapi.testclient import TestClient

from conftest import TEST_PASSWORD, acknowledged

pytestmark = pytest.mark.skip(reason="portal not built yet (docs/design/portal.md)")

DOCX = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


# --- reading pages ------------------------------------------------------------------------------


class Page(HTMLParser):
    """Forms (action, method, fields, selects, checkboxes), links and visible text of a page."""

    def __init__(self, html: str) -> None:
        super().__init__()
        self.forms: list[dict] = []
        self.links: list[str] = []
        self.chunks: list[str] = []
        self._select: str | None = None
        self.feed(html)
        self.text = " ".join(" ".join(self.chunks).split())

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = {k: v or "" for k, v in attrs}
        if tag == "form":
            self.forms.append({"action": a.get("action", ""), "method": a.get("method", "get").lower(),
                               "enctype": a.get("enctype", ""), "fields": {}, "selects": {}, "checkboxes": []})
        elif tag == "a" and "href" in a:
            self.links.append(a["href"])
        elif self.forms and tag == "input" and a.get("name"):
            kind = a.get("type", "text").lower()
            if kind == "checkbox":
                self.forms[-1]["checkboxes"].append(a["name"])
            elif kind != "file":
                self.forms[-1]["fields"][a["name"]] = a.get("value", "")
        elif self.forms and tag == "select":
            self._select = a.get("name")
            self.forms[-1]["selects"][self._select] = []
        elif self.forms and tag == "option" and self._select:
            self.forms[-1]["selects"][self._select].append(a.get("value", ""))

    def handle_endtag(self, tag: str) -> None:
        if tag == "select":
            self._select = None

    def handle_data(self, data: str) -> None:
        self.chunks.append(data)

    def form(self, action_end: str) -> dict:
        found = [f for f in self.forms if urlsplit(f["action"]).path.endswith(action_end)]
        assert found, f"no form ending {action_end!r}; forms: {[f['action'] for f in self.forms]}"
        return found[0]

    def has_form(self, action_end: str) -> bool:
        return any(urlsplit(f["action"]).path.endswith(action_end) for f in self.forms)


def page(resp) -> Page:
    return Page(resp.text)


def submit(client: TestClient, form: dict, files: dict | None = None, follow: bool = True, **data: str):
    """Post a form with its own hidden fields (csrf_token, notice_version, back, next) plus `data`."""
    assert form["method"] == "post"
    body = {**form["fields"], **data}
    return client.post(form["action"], data=body, files=files, follow_redirects=follow)


def portal_login(client: TestClient, email: str, path: str = "/login", follow: bool = True):
    form = page(client.get(path)).form("/login")
    return submit(client, form, follow=follow, email=email, password=TEST_PASSWORD)


def _docx(*lines: str) -> bytes:
    from docx import Document

    d = Document()
    for line in lines:
        d.add_paragraph(line)
    buf = io.BytesIO()
    d.save(buf)
    return buf.getvalue()


# --- set-up through the API (already built and tested) -----------------------------------------


@pytest.fixture
def world(sign_in):
    from jobsboard.api import app

    def client(email: str | None = None) -> TestClient:
        c = TestClient(app)
        return sign_in(c, email) if email else c

    recruiter = client("recruiter.us@example.com")

    def posting(office: str = "us-nyc", title: str | None = None, manager: str | None = None) -> tuple[str, str]:
        title = title or f"Portal {uuid.uuid4().hex[:8]}"
        body = {"title": title, "description": "Line one.", "level": "Mid", "location": "Somewhere",
                "office_id": office, "required_skills": ["Java"], "preferred_skills": ["SQL"]}
        if manager:
            body["hiring_manager_email"] = manager
        return recruiter.post("/postings", json=body).json()["posting_id"], title

    def apply(applicant: TestClient, posting_id: str) -> str:
        return applicant.post(f"/postings/{posting_id}/applications",
                              json=acknowledged(applicant, posting_id)).json()["application_id"]

    def move(application_id: str, *stages: str) -> None:
        for stage in stages:
            recruiter.post(f"/applications/{application_id}/stage", json={"to_stage": stage})

    return {"client": client, "recruiter": recruiter, "posting": posting, "apply": apply, "move": move}


# --- UI-1 sign-in -------------------------------------------------------------------------------


def test_ui1_sign_in(world):
    c = world["client"]()
    first = c.get("/", follow_redirects=False)
    assert first.status_code == 303 and urlsplit(first.headers["location"]).path == "/login"
    landed = portal_login(c, "applicant.us@example.com")
    assert landed.status_code == 200 and urlsplit(str(landed.url)).path == "/jobs"
    assert "Alex Applicant" in page(landed).text

    wrong = world["client"]()
    form = page(wrong.get("/login")).form("/login")
    resp = submit(wrong, form, email="applicant.us@example.com", password="not-the-password")
    assert resp.status_code == 401 and "Email or password is wrong." in page(resp).text
    assert "jobsboard_session" not in wrong.cookies


# --- UI-2 apply ---------------------------------------------------------------------------------


def test_ui2_apply(world):
    posting_id, title = world["posting"]()
    applicant = world["client"]("applicant.us@example.com")
    notice = applicant.get(f"/postings/{posting_id}/privacy-notice").json()
    shown = page(applicant.get(f"/jobs/{posting_id}"))
    assert notice["controller"]["legal_entity"] in shown.text
    form = shown.form(f"/jobs/{posting_id}/apply")
    assert "notice_acknowledged" in form["checkboxes"]

    unticked = submit(applicant, form)
    assert unticked.status_code == 422
    assert not [a for a in applicant.get("/me/applications").json()["applications"] if a["posting_id"] == posting_id]

    sent = submit(applicant, form, notice_acknowledged="yes")
    assert sent.status_code == 200 and urlsplit(str(sent.url)).path.startswith("/my/applications/")
    assert "Application sent." in page(sent).text
    mine = page(applicant.get("/my/applications")).text
    assert title in mine and "Received" in mine


# --- UI-3 upload --------------------------------------------------------------------------------


def test_ui3_upload(world, tmp_path, monkeypatch):
    monkeypatch.setenv("JOBSBOARD_STORAGE_DIR", str(tmp_path))
    posting_id, _ = world["posting"]()
    applicant = world["client"]("applicant.us@example.com")
    application_id = world["apply"](applicant, posting_id)
    form = page(applicant.get(f"/my/applications/{application_id}")).form("/documents")
    assert form["enctype"] == "multipart/form-data"
    resp = submit(applicant, form, files={"file": ("alex-resume.docx", _docx("Skills: Java"), DOCX)})
    assert resp.status_code == 200
    shown = page(resp).text
    assert "alex-resume.docx" in shown and "Processing" in shown


# --- UI-4 review --------------------------------------------------------------------------------


def test_ui4_review_held_resume(world, tmp_path, monkeypatch):
    from jobsboard.adapters.clamav import FakeScanner
    from jobsboard.adapters.context import fake_context
    from jobsboard.orchestrator.runner import run_inline

    monkeypatch.setenv("JOBSBOARD_STORAGE_DIR", str(tmp_path))
    ctx = fake_context(tmp_path, scanner=FakeScanner.clean())
    posting_id, _ = world["posting"](office="uk-lon")
    applicant = world["client"]("applicant.uk@example.com")
    application_id = world["apply"](applicant, posting_id)
    applicant.post(f"/applications/{application_id}/documents", files={"file": (
        "cv.docx", _docx("Skills: Java, SQL", "Health: I have type 1 diabetes."), DOCX)})
    recruiter = world["recruiter"]
    run_id = recruiter.get(f"/applications/{application_id}/workflow").json()["runs"][-1]["run_id"]
    assert run_inline(run_id, ctx=ctx) == "paused"

    shown = page(recruiter.get(f"/recruiter/applications/{application_id}"))
    assert "Held for review" in shown.text
    assert shown.has_form(f"/workflow-runs/{run_id}/refuse")
    approved = submit(recruiter, shown.form(f"/workflow-runs/{run_id}/approve"))
    assert approved.status_code == 200 and "Approved. Processing continues." in page(approved).text

    assert run_inline(run_id, ctx=ctx) == "done"
    detail = recruiter.get(f"/applications/{application_id}").json()
    final = page(recruiter.get(f"/recruiter/applications/{application_id}")).text
    assert str(detail["fit_score"]) in final and detail["explanation"] in final


# --- UI-5 stage move ----------------------------------------------------------------------------


def test_ui5_stage_move(world):
    posting_id, title = world["posting"]()
    applicant = world["client"]("applicant.us@example.com")
    application_id = world["apply"](applicant, posting_id)
    recruiter = world["recruiter"]
    form = page(recruiter.get(f"/recruiter/postings/{posting_id}")).form(f"/applications/{application_id}/stage")
    assert "Screened" in form["selects"]["to_stage"]
    moved = submit(recruiter, form, to_stage="Screened")
    assert moved.status_code == 200 and "Stage changed." in page(moved).text
    stages = recruiter.get(f"/postings/{posting_id}/pipeline").json()["stages"]
    assert application_id in stages["Screened"]
    mine = page(applicant.get("/my/applications")).text
    assert title in mine and "Under review" in mine

    world["move"](application_id, "Rejected")
    refused = submit(recruiter, form, to_stage="Interview")
    assert refused.status_code == 409
    assert "Rejected" in page(refused).text and "Interview" in page(refused).text


# --- UI-6 comparison ----------------------------------------------------------------------------


def test_ui6_comparison_hides_the_managers_report(world):
    posting_id, title = world["posting"](manager="manager.us@example.com")
    us = world["client"]("applicant.us@example.com")  # reports to manager.us
    uk = world["client"]("applicant.uk@example.com")
    for applicant in (us, uk):
        world["move"](world["apply"](applicant, posting_id), "Screened", "Interview")
    manager = world["client"]("manager.us@example.com")
    home = page(manager.get("/manager"))
    assert title in home.text
    link = [h for h in home.links if urlsplit(h).path == f"/manager/postings/{posting_id}/compare"]
    assert link
    compared = page(manager.get(link[0])).text
    assert "Sam Applicant" in compared
    assert "Alex Applicant" not in compared and "1 candidate not shown." in compared


# --- UI-7 withdraw and erase --------------------------------------------------------------------


def test_ui7_withdraw_then_erase(world):
    posting_id, title = world["posting"]()
    applicant = world["client"]("applicant.us@example.com")
    application_id = world["apply"](applicant, posting_id)
    url = f"/my/applications/{application_id}"
    withdrawn = submit(applicant, page(applicant.get(url)).form("/withdraw"), confirm="yes")
    after = page(withdrawn)
    assert withdrawn.status_code == 200 and "Withdrawn" in after.text
    assert not after.has_form("/documents") and not after.has_form("/withdraw")

    erased = submit(applicant, after.form("/erase"), confirm="yes")
    assert erased.status_code == 200 and urlsplit(str(erased.url)).path == "/my/applications"
    assert title not in page(erased).text


# --- UI-8 access --------------------------------------------------------------------------------


def test_ui8_access(world):
    signed_out = world["client"]()
    resp = signed_out.get("/recruiter", follow_redirects=False)
    where = urlsplit(resp.headers["location"])
    assert resp.status_code == 303 and where.path == "/login" and parse_qs(where.query)["next"] == ["/recruiter"]

    c = world["client"]()
    after = portal_login(c, "recruiter.us@example.com", path="/login?next=//evil.example", follow=False)
    assert after.status_code == 303
    assert not after.headers["location"].startswith("//") and "evil.example" not in after.headers["location"]

    applicant = world["client"]("applicant.us@example.com")
    assert applicant.get("/recruiter").status_code == 403
    posting_id, _ = world["posting"]()
    others = world["apply"](world["client"]("applicant.uk@example.com"), posting_id)
    assert applicant.get(f"/my/applications/{others}").status_code == 404


# --- UI-9 CSRF ----------------------------------------------------------------------------------


def test_ui9_csrf(world):
    posting_id, _ = world["posting"]()
    applicant = world["client"]("applicant.us@example.com")
    form = page(applicant.get(f"/jobs/{posting_id}")).form("/apply")
    assert submit(applicant, form, notice_acknowledged="yes", csrf_token="wrong").status_code == 403
    assert not [a for a in applicant.get("/me/applications").json()["applications"] if a["posting_id"] == posting_id]

    application_id = world["apply"](applicant, posting_id)
    recruiter = world["recruiter"]
    move = page(recruiter.get(f"/recruiter/postings/{posting_id}")).form(f"/applications/{application_id}/stage")
    no_token = {k: v for k, v in move["fields"].items() if k != "csrf_token"} | {"to_stage": "Screened"}
    assert recruiter.post(move["action"], data=no_token).status_code == 403
    assert application_id in recruiter.get(f"/postings/{posting_id}/pipeline").json()["stages"]["Applied"]


# --- UI-10 escaping and headers -----------------------------------------------------------------


def test_ui10_escaping_and_headers(world):
    world["posting"](title=f"<script>alert(1)</script> {uuid.uuid4().hex[:6]}")
    applicant = world["client"]("applicant.us@example.com")
    board = applicant.get("/jobs")
    assert "<script>alert(1)</script>" not in board.text and "&lt;script&gt;" in board.text
    for resp in (board, world["client"]().get("/login")):
        assert "default-src 'self'" in resp.headers["content-security-policy"]
        assert "frame-ancestors 'none'" in resp.headers["content-security-policy"]
        assert resp.headers["x-content-type-options"] == "nosniff"
        assert resp.headers["referrer-policy"] == "same-origin"
        assert resp.headers["cache-control"] == "no-store"


# --- UI-11 create posting -----------------------------------------------------------------------


def test_ui11_create_posting(world):
    recruiter = world["recruiter"]
    form = page(recruiter.get("/recruiter/postings/new")).form("/recruiter/postings/new")
    assert "us-nyc" in form["selects"]["office_id"]
    title = f"Created {uuid.uuid4().hex[:6]}"
    made = submit(recruiter, form, title=title, description="Builds things.", level="Senior", location="NY",
                  office_id="us-nyc", required_skills="Java, PostgreSQL,", preferred_skills="Kubernetes",
                  hiring_manager_email="")
    assert made.status_code == 200 and urlsplit(str(made.url)).path.startswith("/recruiter/postings/")
    shown = page(made).text
    assert "Posting created." in shown and title in shown
    assert shown.index("Java") < shown.index("PostgreSQL")

    no_title = submit(recruiter, form, title="", description="x", level="Mid", location="NY", office_id="us-nyc",
                      required_skills="Java", preferred_skills="", hiring_manager_email="")
    assert no_title.status_code == 422 and "empty" in page(no_title).text


# --- UI-12 notifications ------------------------------------------------------------------------


def test_ui12_notifications(world):
    posting_id, title = world["posting"]()
    applicant = world["client"]("applicant.us@example.com")
    world["move"](world["apply"](applicant, posting_id), "Screened")
    from sqlalchemy import select

    from jobsboard.db.engine import transaction
    from jobsboard.orchestrator.models import WorkflowRunRow
    from jobsboard.orchestrator.runner import run_inline

    with transaction() as s:
        run_ids = s.execute(select(WorkflowRunRow.id).where(
            WorkflowRunRow.workflow == "notification", WorkflowRunRow.status == "running")).scalars().all()
    for run_id in run_ids:
        run_inline(run_id)
    shown = page(applicant.get("/notifications")).text
    assert f"Your application for {title} is now: Under review." in shown
