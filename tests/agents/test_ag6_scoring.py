"""Contract tests for AG-6 Gauge (docs/design/AG-6.md §6, §7, §9), written in the design step before
any Gauge code existed. Not built yet, so the whole module is skipped with a reason naming AG-6. Do
not delete or weaken these tests; remove the skip only when Gauge is built, with Aditya's approval."""
from __future__ import annotations

import io
import uuid
from datetime import UTC, datetime

import pytest

pytestmark = pytest.mark.skip(reason="AG-6 Gauge not built yet (needs AG-5 Scout)")

DOCX_TYPE = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


def _agent():
    from jobsboard.agents.scoring import ScoringAgent

    return ScoringAgent()


def _ctx():
    from jobsboard.agents.base import AgentContext

    return AgentContext()


def _input(application_id: str, document_id: str, skills: list[str], current: bool = True):
    from jobsboard.agents.scoring import ScoringInput

    return ScoringInput(document_id=document_id, application_id=application_id, current=current, skills=skills)


@pytest.fixture
def scored_setup(new_application):
    """`scored_setup(required, preferred)` -> (application_id, document_id) with a clean document."""
    from jobsboard.auth.admin import get_user_by_email
    from jobsboard.db.documents import create_document, mark_clean
    from jobsboard.db.engine import transaction
    from jobsboard.db.models import ApplicationRow
    from jobsboard.db.postings import create_posting
    from jobsboard.postings import make_draft

    def _make(required=("Java", "PostgreSQL"), preferred=("Kubernetes",)):
        _, application_id = new_application("applicant.us@example.com")
        document_id = uuid.uuid4().hex
        with transaction() as s:
            draft = make_draft("Gauge check", "x", "Mid", "New York", "us-nyc", list(required), list(preferred))
            posting = create_posting(s, draft, get_user_by_email(s, "recruiter.us@example.com").id,
                                     now=lambda: datetime.now(UTC))
            s.get(ApplicationRow, application_id).posting_id = posting["posting_id"]
            create_document(s, document_id=document_id, application_id=application_id, filename="cv.docx",
                            declared_content_type=None, upload_key=f"uploads/{document_id}", size=1,
                            sha256="0" * 64, uploaded_at=datetime.now(UTC))
            mark_clean(s, document_id, storage_key=f"clean/{document_id}", engine_version="test",
                       now=datetime.now(UTC))
        return application_id, document_id
    return _make


def _stored(application_id: str):
    from jobsboard.db.engine import transaction
    from jobsboard.db.scores import score_view

    with transaction() as s:
        return score_view(s, application_id)


# --- R1, R2, R3 ---------------------------------------------------------------------------------


def test_scores_with_s4_rules_and_stores_it(scored_setup):
    application_id, document_id = scored_setup()
    result = _agent().run(_input(application_id, document_id, ["java", "Kubernetes"]), _ctx())
    assert result.status.value == "ok"
    out = result.output
    assert out.scored and out.fit_score == 65  # 0.7 * 1/2 + 0.3 * 1 = 0.65
    assert (out.matched_required, out.missing_required) == (["Java"], ["PostgreSQL"])
    assert (out.matched_preferred, out.missing_preferred, out.meets_minimum) == (["Kubernetes"], [], False)
    stored = _stored(application_id)
    assert (stored["fit_score"], stored["scorer_version"]) == (65, out.scorer_version)


def test_a_rerun_leaves_one_row_with_the_same_score(scored_setup):
    application_id, document_id = scored_setup()
    _agent().run(_input(application_id, document_id, ["Java"]), _ctx())
    _agent().run(_input(application_id, document_id, ["Java"]), _ctx())
    from sqlalchemy import text

    from jobsboard.db.engine import transaction

    with transaction() as s:
        assert s.execute(text("SELECT count(*) FROM scores WHERE application_id = :a"),
                         {"a": application_id}).scalar_one() == 1
    assert _stored(application_id)["fit_score"] == 35


def test_weights_are_read_when_run(scored_setup, monkeypatch):
    from fractions import Fraction

    from jobsboard import settings

    monkeypatch.setattr(settings, "W_REQ", Fraction("0.5"))
    monkeypatch.setattr(settings, "W_PREF", Fraction("0.5"))
    application_id, document_id = scored_setup()
    assert _agent().run(_input(application_id, document_id, ["Kubernetes"]), _ctx()).output.fit_score == 50


@pytest.mark.parametrize(("required", "preferred", "expected"), [
    ((), (), 100), (("Go",), ("Rust",), 0), (("Go",), (), 30), ((), ("Rust",), 70),
])
def test_no_skills_found_scores_by_which_kinds_the_posting_has(scored_setup, required, preferred, expected):
    """S-4 §7: 100 with no posting skills; else 0, 30 or 70."""
    application_id, document_id = scored_setup(required, preferred)
    assert _agent().run(_input(application_id, document_id, []), _ctx()).output.fit_score == expected


# --- R4, R5, R6 ---------------------------------------------------------------------------------


def test_never_changes_the_stage(scored_setup):
    from jobsboard.db.engine import transaction
    from jobsboard.db.models import ApplicationRow

    application_id, document_id = scored_setup()
    _agent().run(_input(application_id, document_id, []), _ctx())
    with transaction() as s:
        assert s.get(ApplicationRow, application_id).stage == "Applied"


def test_not_current_stores_nothing_and_keeps_the_old_score(scored_setup):
    application_id, document_id = scored_setup()
    _agent().run(_input(application_id, document_id, ["Java", "PostgreSQL", "Kubernetes"]), _ctx())
    out = _agent().run(_input(application_id, document_id, [], current=False), _ctx()).output
    assert (out.scored, out.fit_score, out.meets_minimum, out.scorer_version) == (False, None, None, None)
    assert out.matched_required == out.missing_required == []
    assert _stored(application_id)["fit_score"] == 100


def test_a_missing_application_is_retried(scored_setup):
    result = _agent().run(_input(uuid.uuid4().hex, uuid.uuid4().hex, []), _ctx())
    assert (result.status.value, result.reason) == ("retry", "subject missing")


# --- the whole document workflow (§9) -----------------------------------------------------------


def test_a_us_resume_runs_through_all_six_steps_to_a_score(sign_in, new_application, tmp_path, monkeypatch):
    from docx import Document
    from fastapi.testclient import TestClient

    from jobsboard.adapters.clamav import FakeScanner
    from jobsboard.adapters.context import fake_context
    from jobsboard.api import app
    from jobsboard.orchestrator.runner import run_inline

    monkeypatch.setenv("JOBSBOARD_STORAGE_DIR", str(tmp_path))
    recruiter = sign_in(TestClient(app))
    posting_id = recruiter.post("/postings", json={
        "title": "Six steps", "description": "x", "level": "Mid", "location": "New York", "office_id": "us-nyc",
        "required_skills": ["Java"], "preferred_skills": ["Kubernetes"]}).json()["posting_id"]
    from conftest import acknowledged

    alex = sign_in(TestClient(app), "applicant.us@example.com")
    application_id = alex.post(f"/postings/{posting_id}/applications",
                               json=acknowledged(alex, posting_id)).json()["application_id"]
    d = Document()
    d.add_paragraph("Skills: Java, SQL")
    buf = io.BytesIO()
    d.save(buf)
    alex.post(f"/applications/{application_id}/documents",
              files={"file": ("cv.docx", buf.getvalue(), DOCX_TYPE)})

    (run,) = [r for r in recruiter.get(f"/applications/{application_id}/workflow").json()["runs"]
              if r["workflow"] == "document"]
    run_inline(run["run_id"], ctx=fake_context(tmp_path, scanner=FakeScanner.eicar_aware()))
    (run,) = [r for r in recruiter.get(f"/applications/{application_id}/workflow").json()["runs"]
              if r["workflow"] == "document"]
    assert run["status"] == "done"
    assert [s["step"] for s in run["steps"]] == [
        "intake", "security_scan", "extraction", "compliance", "skill_extraction", "scoring"]
    shown = recruiter.get(f"/applications/{application_id}").json()
    assert (shown["fit_score"], shown["matched_required"], shown["missing_preferred"]) == (70, ["Java"], ["Kubernetes"])
