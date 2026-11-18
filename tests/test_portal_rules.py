"""Portal rules and details (docs/design/portal.md §4.3, §4.7, R1–R8), added by the build. The
acceptance checks UI-1 to UI-12 are in tests/test_portal.py; this file reuses its page helpers."""
# ruff: noqa: F811  (the `world` fixture is imported from test_portal and used as an argument)
from __future__ import annotations

import uuid
from urllib.parse import parse_qs, urlsplit

import pytest
from test_portal import _docx, page, portal_login, submit, world  # noqa: F401  (world is a fixture)

DOCX = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


# --- sign-in, sign-out, sessions ----------------------------------------------------------------


def test_a_signed_in_user_at_login_goes_home(world):
    for email, home in (("applicant.us@example.com", "/jobs"), ("recruiter.us@example.com", "/recruiter"),
                        ("manager.us@example.com", "/manager")):
        resp = world["client"](email).get("/login", follow_redirects=False)
        assert (resp.status_code, resp.headers["location"]) == (303, home)


def test_login_needs_its_csrf_cookie(world):
    c = world["client"]()
    form = page(c.get("/login")).form("/login")
    c.cookies.clear()
    resp = submit(c, form, email="applicant.us@example.com", password="x")
    assert resp.status_code == 403 and "Your sign-in form expired." in page(resp).text
    assert "jobsboard_session" not in c.cookies


def test_two_login_tabs_share_one_token(world):
    c = world["client"]()
    first = page(c.get("/login")).form("/login")
    page(c.get("/login"))  # a second tab
    assert submit(c, first, follow=False, email="applicant.us@example.com",
                  password=__import__("conftest").TEST_PASSWORD).status_code == 303


def test_empty_fields_are_a_wrong_password(world):
    c = world["client"]()
    resp = submit(c, page(c.get("/login")).form("/login"), email="", password="")
    assert resp.status_code == 401 and "Email or password is wrong." in page(resp).text


def test_sign_out(world):
    c = world["client"]()
    jobs = page(portal_login(c, "applicant.us@example.com"))
    out = submit(c, jobs.form("/logout"), follow=False)
    assert (out.status_code, out.headers["location"]) == (303, "/login?done=signed_out")
    assert c.get("/jobs", follow_redirects=False).status_code == 303
    assert "You have signed out." in page(c.get(out.headers["location"])).text


def test_sign_out_needs_the_token_and_get_is_not_allowed(world):
    c = world["client"]("applicant.us@example.com")
    assert c.post("/logout", data={"csrf_token": "wrong"}).status_code == 403
    assert c.get("/jobs").status_code == 200  # still signed in
    resp = c.get("/logout")
    assert resp.status_code == 405 and resp.headers["content-type"].startswith("text/html")


def test_a_stale_cookie_is_cleared(world):
    c = world["client"]()
    c.cookies.set("jobsboard_session", "not-a-session")
    resp = c.get("/jobs", follow_redirects=False)
    assert resp.status_code == 303 and 'jobsboard_session=""' in resp.headers.get("set-cookie", "")


def test_a_signed_out_post_returns_to_its_page(world):
    posting_id, _ = world["posting"]()
    resp = world["client"]().post(f"/jobs/{posting_id}/apply", data={"csrf_token": "x"}, follow_redirects=False)
    query = parse_qs(urlsplit(resp.headers["location"]).query)
    assert resp.status_code == 303 and query == {"next": [f"/jobs/{posting_id}"], "done": ["signed_in_again"]}


@pytest.mark.parametrize("bad", ["//evil.example", "/\\evil.example", "https://evil.example/", "javascript:x"])
def test_unsafe_next_is_ignored(world, bad):
    c = world["client"]()
    form = page(c.get("/login", params={"next": bad})).form("/login")
    assert "next" not in form["fields"]
    resp = portal_login(c, "applicant.us@example.com", path="/login", follow=False)
    assert resp.headers["location"] == "/jobs"


def test_a_safe_next_is_followed(world):
    resp = portal_login(world["client"](), "applicant.us@example.com", path="/login?next=/notifications",
                        follow=False)
    assert resp.headers["location"] == "/notifications"


# --- order of checks, unknown paths, headers ----------------------------------------------------


def test_role_is_checked_before_existence(world):
    applicant = world["client"]("applicant.us@example.com")
    assert applicant.get(f"/recruiter/applications/{uuid.uuid4().hex}").status_code == 403
    assert world["recruiter"].get(f"/recruiter/applications/{uuid.uuid4().hex}").status_code == 404


def test_unknown_portal_paths_are_html_and_api_paths_stay_json(world):
    c = world["client"]("applicant.us@example.com")
    resp = c.get("/jobs/a/b/c")
    assert resp.status_code == 404 and "Not found" in page(resp).text
    assert c.get("/no-such-api-path").json() == {"detail": "Not Found"}
    assert "content-security-policy" not in c.get("/postings").headers  # the API's JSON is unchanged


def test_static_css_is_served_cacheable(world):
    resp = world["client"]().get("/static/portal.css")
    assert resp.status_code == 200 and resp.headers["content-type"].startswith("text/css")
    assert resp.headers["cache-control"] == "public, max-age=3600"
    assert resp.headers["x-content-type-options"] == "nosniff"


def test_a_done_code_shows_only_on_its_page(world):
    c = world["client"]("applicant.us@example.com")
    assert "Application sent." not in page(c.get("/jobs?done=applied")).text
    assert "<b>" not in c.get("/jobs?done=<b>x</b>").text


# --- applicant ----------------------------------------------------------------------------------


def test_a_closed_posting_has_no_apply_form(world):
    posting_id, _ = world["posting"]()
    world["recruiter"].post(f"/postings/{posting_id}/close")
    shown = page(world["client"]("applicant.us@example.com").get(f"/jobs/{posting_id}"))
    assert "This job is closed." in shown.text and not shown.has_form("/apply")


def test_a_changed_notice_says_so(world):
    posting_id, _ = world["posting"]()
    applicant = world["client"]("applicant.us@example.com")
    form = page(applicant.get(f"/jobs/{posting_id}")).form("/apply")
    resp = submit(applicant, form, notice_acknowledged="yes", notice_version="an-old-version")
    assert resp.status_code == 422 and "The privacy notice has changed." in page(resp).text


def test_applying_twice_is_refused(world):
    posting_id, _ = world["posting"]()
    applicant = world["client"]("applicant.us@example.com")
    form = page(applicant.get(f"/jobs/{posting_id}")).form("/apply")
    submit(applicant, form, notice_acknowledged="yes")
    again = submit(applicant, form, notice_acknowledged="yes")
    assert again.status_code == 409 and "You have already applied for this job." in page(again).text


def test_confirmations_are_required(world):
    posting_id, _ = world["posting"]()
    applicant = world["client"]("applicant.us@example.com")
    application_id = world["apply"](applicant, posting_id)
    shown = page(applicant.get(f"/my/applications/{application_id}"))
    for action in ("/withdraw", "/erase"):
        resp = submit(applicant, shown.form(action))
        assert resp.status_code == 422 and "Tick the box to confirm." in page(resp).text
    assert "Received" in page(applicant.get(f"/my/applications/{application_id}")).text


def test_upload_without_a_file(world, tmp_path, monkeypatch):
    monkeypatch.setenv("JOBSBOARD_STORAGE_DIR", str(tmp_path))
    posting_id, _ = world["posting"]()
    applicant = world["client"]("applicant.us@example.com")
    application_id = world["apply"](applicant, posting_id)
    form = page(applicant.get(f"/my/applications/{application_id}")).form("/documents")
    resp = submit(applicant, form, files={"file": ("", b"", "application/octet-stream")})
    assert resp.status_code == 422 and "Choose a file to upload." in page(resp).text


def test_the_upload_form_goes_at_five_files(world, tmp_path, monkeypatch):
    monkeypatch.setenv("JOBSBOARD_STORAGE_DIR", str(tmp_path))
    posting_id, _ = world["posting"]()
    applicant = world["client"]("applicant.us@example.com")
    application_id = world["apply"](applicant, posting_id)
    for i in range(5):
        applicant.post(f"/applications/{application_id}/documents",
                       files={"file": (f"cv{i}.docx", _docx("Skills: Java"), DOCX)})
    shown = page(applicant.get(f"/my/applications/{application_id}"))
    assert not shown.has_form("/documents") and "You have uploaded 5 of 5 files." in shown.text


def test_withdraw_from_a_final_stage_names_labels(world):
    posting_id, _ = world["posting"]()
    applicant = world["client"]("applicant.us@example.com")
    application_id = world["apply"](applicant, posting_id)
    form = page(applicant.get(f"/my/applications/{application_id}")).form("/withdraw")
    world["move"](application_id, "Rejected")
    resp = submit(applicant, form, confirm="yes")
    assert resp.status_code == 409
    assert "can't move from Not progressing to Withdrawn" in page(resp).text


def test_another_applicants_application_cannot_be_changed(world):
    posting_id, _ = world["posting"]()
    owner = world["client"]("applicant.uk@example.com")
    application_id = world["apply"](owner, posting_id)
    other = world["client"]("applicant.us@example.com")
    token = page(other.get("/my/applications")).form("/logout")["fields"]["csrf_token"]
    for action in ("withdraw", "erase"):
        resp = other.post(f"/my/applications/{application_id}/{action}", data={"csrf_token": token, "confirm": "yes"})
        assert resp.status_code == 404
    assert application_id in world["recruiter"].get(f"/postings/{posting_id}/pipeline").json()["stages"]["Applied"]


# --- recruiter ----------------------------------------------------------------------------------


def test_recruiter_home_lists_closed_postings_with_counts(world):
    posting_id, title = world["posting"]()
    world["apply"](world["client"]("applicant.us@example.com"), posting_id)
    world["recruiter"].post(f"/postings/{posting_id}/close")
    shown = page(world["recruiter"].get("/recruiter"))
    assert title in shown.text and any(h == f"/recruiter/postings/{posting_id}" for h in shown.links)


def test_an_unknown_stage_is_422(world):
    posting_id, _ = world["posting"]()
    application_id = world["apply"](world["client"]("applicant.us@example.com"), posting_id)
    form = page(world["recruiter"].get(f"/recruiter/postings/{posting_id}")).form(f"/{application_id}/stage")
    resp = submit(world["recruiter"], form, to_stage="Hired")
    assert resp.status_code == 422 and "Choose a stage from the list." in page(resp).text


def test_final_stages_have_no_move_form_and_offer_offers_only_withdrawn(world):
    posting_id, _ = world["posting"]()
    first = world["apply"](world["client"]("applicant.us@example.com"), posting_id)
    second = world["apply"](world["client"]("applicant.uk@example.com"), posting_id)
    world["move"](first, "Rejected")
    world["move"](second, "Screened", "Interview", "Offer")
    shown = page(world["recruiter"].get(f"/recruiter/postings/{posting_id}"))
    assert not shown.has_form(f"/{first}/stage")
    assert shown.form(f"/{second}/stage")["selects"]["to_stage"] == ["Withdrawn"]


def test_the_application_page_moves_and_returns_to_itself(world):
    posting_id, _ = world["posting"]()
    application_id = world["apply"](world["client"]("applicant.us@example.com"), posting_id)
    recruiter = world["recruiter"]
    form = page(recruiter.get(f"/recruiter/applications/{application_id}")).form(f"/{application_id}/stage")
    resp = submit(recruiter, form, to_stage="Screened")
    assert urlsplit(str(resp.url)).path == f"/recruiter/applications/{application_id}"
    assert "Stage changed." in page(resp).text and "Alex Applicant" in page(resp).text


def test_hiring_manager_set_refused_and_cleared(world):
    posting_id, _ = world["posting"]()
    recruiter = world["recruiter"]
    form = page(recruiter.get(f"/recruiter/postings/{posting_id}")).form("/hiring-manager")
    bad = submit(recruiter, form, hiring_manager_email="applicant.us@example.com")
    assert bad.status_code == 422 and "not a hiring manager" in page(bad).text
    ok = submit(recruiter, form, hiring_manager_email="manager.us@example.com")
    assert "Hiring manager updated." in page(ok).text and "Morgan Manager" in page(ok).text
    submit(recruiter, form, hiring_manager_email="")
    assert recruiter.get(f"/postings/{posting_id}").json()["hiring_manager"] is None


def test_close_a_posting(world):
    posting_id, _ = world["posting"]()
    recruiter = world["recruiter"]
    form = page(recruiter.get(f"/recruiter/postings/{posting_id}")).form("/close")
    assert submit(recruiter, form).status_code == 422
    closed = page(submit(recruiter, form, confirm="yes"))
    assert "Posting closed." in closed.text and not closed.has_form("/close")
    assert recruiter.get(f"/postings/{posting_id}").json()["status"] == "closed"


@pytest.fixture
def held(world, tmp_path, monkeypatch):
    from jobsboard.adapters.clamav import FakeScanner
    from jobsboard.adapters.context import fake_context
    from jobsboard.orchestrator.runner import run_inline

    monkeypatch.setenv("JOBSBOARD_STORAGE_DIR", str(tmp_path))
    ctx = fake_context(tmp_path, scanner=FakeScanner.clean())
    posting_id, _ = world["posting"](office="uk-lon")
    applicant = world["client"]("applicant.uk@example.com")
    application_id = world["apply"](applicant, posting_id)
    applicant.post(f"/applications/{application_id}/documents", files={"file": (
        "cv.docx", _docx("Skills: Java", "Health: I have type 1 diabetes."), DOCX)})
    run_id = world["recruiter"].get(f"/applications/{application_id}/workflow").json()["runs"][-1]["run_id"]
    run_inline(run_id, ctx=ctx)
    return application_id, run_id, ctx


def test_refuse_through_the_page(world, held):
    application_id, run_id, _ = held
    recruiter = world["recruiter"]
    shown = page(recruiter.get(f"/recruiter/applications/{application_id}"))
    resp = submit(recruiter, shown.form(f"/{run_id}/refuse"))
    assert "Refused. Processing stopped." in page(resp).text
    runs = recruiter.get(f"/applications/{application_id}/workflow").json()["runs"]
    assert [r["status"] for r in runs if r["run_id"] == run_id] == ["rejected"]


def test_reviewing_twice_says_it_is_no_longer_waiting(world, held):
    application_id, run_id, _ = held
    recruiter = world["recruiter"]
    form = page(recruiter.get(f"/recruiter/applications/{application_id}")).form(f"/{run_id}/approve")
    submit(recruiter, form)
    again = submit(recruiter, form)
    assert again.status_code == 409 and "no longer waiting for review (it is Running)" in page(again).text


def test_the_reviewer_is_shown_by_name(world, held):
    application_id, run_id, ctx = held
    recruiter = world["recruiter"]
    submit(recruiter, page(recruiter.get(f"/recruiter/applications/{application_id}")).form(f"/{run_id}/approve"))
    assert "Riley Recruiter" in page(recruiter.get(f"/recruiter/applications/{application_id}")).text


# --- hiring manager -----------------------------------------------------------------------------


def test_comparison_access(world):
    posting_id, _ = world["posting"]()  # no manager assigned
    manager = world["client"]("manager.us@example.com")
    assert manager.get(f"/manager/postings/{posting_id}/compare").status_code == 404
    assert world["client"]("applicant.us@example.com").get(f"/manager/postings/{posting_id}/compare").status_code == 403
    assert world["recruiter"].get(f"/manager/postings/{posting_id}/compare").status_code == 200
    assert world["recruiter"].get("/manager").status_code == 403


def test_hiring_for_lists_open_before_closed(world):
    closed_id, closed_title = world["posting"](manager="manager.us@example.com")
    world["recruiter"].post(f"/postings/{closed_id}/close")
    _, open_title = world["posting"](manager="manager.us@example.com")
    text = page(world["client"]("manager.us@example.com").get("/manager")).text
    assert text.index(open_title) < text.index(closed_title)


# --- browser review fixes (LEDGER entry 77) ----------------------------------------------------


def test_the_hiring_managers_email_is_shown_and_prefilled(world):
    posting_id, _ = world["posting"](manager="manager.us@example.com")
    shown = page(world["recruiter"].get(f"/recruiter/postings/{posting_id}"))
    assert "Morgan Manager (manager.us@example.com)" in shown.text
    assert shown.form("/hiring-manager")["fields"]["hiring_manager_email"] == "manager.us@example.com"
    assert "Morgan Manager (manager.us@example.com)" in page(world["recruiter"].get(f"/jobs/{posting_id}")).text


def test_each_line_of_the_privacy_notice_is_its_own_paragraph(world):
    posting_id, _ = world["posting"]()
    applicant = world["client"]("applicant.us@example.com")
    html = applicant.get(f"/jobs/{posting_id}").text
    notice = applicant.get(f"/postings/{posting_id}/privacy-notice").json()["text"]
    for line in (ln.strip() for ln in notice.splitlines() if ln.strip()):
        assert f"<p>{line}</p>" in html.replace("&#39;", "'")
