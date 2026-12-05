"""Support admin observability: backend-design.md §1.2 (`support_admin`), §3.4 (E8) and INV-16.

Written from the contract (ledger entry 93) before the code. Runs and step attempts are inserted
straight into the Conductor's tables at fixed times far in the future, one year per test, so each
test filters with `since` and sees only its own runs, whatever else is in the test database.
"""
from __future__ import annotations

import json
import uuid
from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import delete, func, select, text
from sqlalchemy.exc import IntegrityError

from jobsboard.api import app
from jobsboard.db.engine import transaction
from jobsboard.orchestrator.models import JobRow, WorkflowRunRow, WorkflowStepRow

ADMIN = "support.admin@example.com"
DOCUMENT_STEPS = ["intake", "security_scan", "extraction", "compliance", "skill_extraction", "scoring",
                  "explanation"]
FUTURE = datetime(2090, 1, 1, tzinfo=UTC)
SECRET = "Resume text that must never leave the database"


@pytest.fixture(autouse=True)
def _no_future_runs() -> None:
    """Remove runs an earlier session of this file left behind (steps and jobs cascade)."""
    with transaction() as s:
        s.execute(delete(WorkflowRunRow).where(WorkflowRunRow.started_at >= FUTURE))


def _run(t0: datetime, status: str, current: str | None, attempts: list[tuple[str, str, int, str | None]],
         *, workflow: str = "document", queued: bool = False, finished: bool = False) -> str:
    """A run started at t0, with attempts (step, status, duration ms, error) one after another."""
    run_id = uuid.uuid4().hex
    with transaction() as s:
        s.add(WorkflowRunRow(id=run_id, workflow=workflow, subject_id=f"subject-{run_id[:8]}", status=status,
                             current_step=current, reason=None, started_at=t0))
        s.flush()
        t, counts = t0, {}
        for step, st_status, ms, error in attempts:
            counts[step] = counts.get(step, 0) + 1
            s.add(WorkflowStepRow(run_id=run_id, step=step, attempt=counts[step], status=st_status,
                                  input_hash="ab" * 32, output={"text": SECRET}, error=error,
                                  started_at=t, finished_at=t + timedelta(milliseconds=ms)))
            t += timedelta(milliseconds=ms)
        if finished:
            s.get(WorkflowRunRow, run_id).finished_at = t
        if queued:
            s.add(JobRow(run_id=run_id, step=current, run_after=t, attempts=0))
    return run_id


def _states(body: dict) -> dict[str, dict[str, str]]:
    return {r["run_id"]: {st["step"]: st["state"] for st in r["steps"]} for r in body["runs"]}


def _get(sign_in, **params) -> dict:
    resp = sign_in(TestClient(app), ADMIN).get("/admin/workflow-runs", params=params)
    assert resp.status_code == 200, resp.text
    return resp.json()


# --- who may read it (INV-16) -----------------------------------------------------------------


def test_signed_out_gets_401() -> None:
    resp = TestClient(app).get("/admin/workflow-runs")
    assert resp.status_code == 401
    assert resp.json() == {"detail": {"error": "not_signed_in"}}


@pytest.mark.parametrize("email", ["recruiter.us@example.com", "manager.us@example.com", "applicant.us@example.com"])
def test_ac37_other_roles_get_403(sign_in, email: str) -> None:
    resp = sign_in(TestClient(app), email).get("/admin/workflow-runs")
    assert resp.status_code == 403
    assert resp.json() == {"detail": {"error": "forbidden"}}


@pytest.mark.parametrize("path", ["/postings/x/pipeline", "/postings/x/ranked", "/applications/x/workflow"])
def test_support_admin_gets_403_on_recruiter_endpoints(sign_in, path: str) -> None:
    assert sign_in(TestClient(app), ADMIN).get(path).status_code == 403


@pytest.mark.parametrize("params", [{"status": "exploded"}, {"workflow": "nope"}, {"limit": 0}, {"limit": 201},
                                    {"since": "yesterday"}])
def test_a_bad_query_value_gets_422(sign_in, params: dict) -> None:
    resp = sign_in(TestClient(app), ADMIN).get("/admin/workflow-runs", params=params)
    assert resp.status_code == 422
    assert isinstance(resp.json()["detail"], list)


def test_the_role_is_allowed_by_the_database_and_nothing_else_is() -> None:
    with pytest.raises(IntegrityError), transaction() as s:
        s.execute(text("UPDATE users SET role = 'root' WHERE email = :e"), {"e": ADMIN})
    with transaction() as s:
        assert s.execute(text("SELECT role FROM users WHERE email = :e"), {"e": ADMIN}).scalar_one() == "support_admin"


# --- what it shows (§3.4) ---------------------------------------------------------------------


def test_ac35_each_step_shows_its_state_attempts_and_timing_in_workflow_order(sign_in) -> None:
    t0 = datetime(2091, 1, 1, tzinfo=UTC)
    run_id = _run(t0, "paused", "extraction", [
        ("intake", "ok", 100, None),
        ("security_scan", "retry", 250, "ScannerUnreachable: timed out"),
        ("security_scan", "ok", 150, None),
        ("extraction", "needs_review", 400, "low OCR confidence"),
    ])
    body = _get(sign_in, since=t0.isoformat())
    (run,) = body["runs"]
    assert run["run_id"] == run_id and run["status"] == "paused" and run["workflow"] == "document"
    assert [st["step"] for st in run["steps"]] == DOCUMENT_STEPS
    states = {st["step"]: (st["state"], st["attempts"], st["duration_ms"]) for st in run["steps"]}
    assert states["intake"] == ("passed", 1, 100)
    assert states["security_scan"] == ("passed", 2, 400)
    assert states["extraction"] == ("needs_review", 1, 400)
    assert states["compliance"] == ("not_reached", 0, None)
    assert run["steps"][2]["error"] == "low OCR confidence"
    assert run["steps"][0]["started_at"] == t0.isoformat()
    assert run["steps"][1]["started_at"] == (t0 + timedelta(milliseconds=100)).isoformat()
    assert [(a["step"], a["attempt"], a["status"]) for a in run["attempts"]] == [
        ("intake", 1, "ok"), ("security_scan", 1, "retry"), ("security_scan", 2, "ok"),
        ("extraction", 1, "needs_review")]
    assert run["duration_ms"] is None and run["finished_at"] is None


def test_ac37_never_returns_outputs_hashes_or_names(sign_in) -> None:
    t0 = datetime(2092, 1, 1, tzinfo=UTC)
    _run(t0, "done", "intake", [("intake", "ok", 10, None)], workflow="notification", finished=True)
    raw = json.dumps(_get(sign_in, since=t0.isoformat()))
    assert SECRET not in raw
    assert "ab" * 32 not in raw
    assert '"output"' not in raw and '"input_hash"' not in raw


def test_failed_retrying_queued_and_rejected_states(sign_in) -> None:
    t0 = datetime(2093, 1, 1, tzinfo=UTC)
    failed = _run(t0, "failed", "security_scan", [("intake", "ok", 10, None)] + [
        ("security_scan", "retry", 1000, "ScannerUnreachable")] * 3, finished=True)
    retrying = _run(t0 + timedelta(minutes=1), "running", "security_scan",
                    [("intake", "ok", 10, None), ("security_scan", "retry", 1000, "ScannerUnreachable")], queued=True)
    queued = _run(t0 + timedelta(minutes=2), "running", "extraction",
                  [("intake", "ok", 10, None), ("security_scan", "ok", 20, None)], queued=True)
    rejected = _run(t0 + timedelta(minutes=3), "rejected", "intake", [("intake", "reject", 5, "not a resume")],
                    finished=True)
    runs = _states(_get(sign_in, since=t0.isoformat()))
    assert runs[failed]["security_scan"] == "failed"
    assert runs[failed]["extraction"] == "not_reached"
    assert runs[retrying]["security_scan"] == "retrying"
    assert runs[queued]["extraction"] == "queued"
    assert runs[rejected]["intake"] == "rejected"
    assert runs[rejected]["security_scan"] == "not_reached"


def test_approved_and_refused_reviews(sign_in) -> None:
    t0 = datetime(2094, 1, 1, tzinfo=UTC)
    approved = _run(t0, "running", "skill_extraction", [("compliance", "approved", 30, "special category data")],
                    queued=True)
    refused = _run(t0 + timedelta(seconds=1), "rejected", "compliance", [("compliance", "refused", 30, "x")],
                   finished=True)
    runs = _states(_get(sign_in, since=t0.isoformat()))
    assert runs[approved]["compliance"] == "approved"
    assert runs[approved]["skill_extraction"] == "queued"
    assert runs[refused]["compliance"] == "refused"


def test_summary_and_agent_statistics(sign_in) -> None:
    t0 = datetime(2095, 1, 1, tzinfo=UTC)
    _run(t0, "done", "explanation", [("intake", "ok", 100, None)], finished=True)
    _run(t0, "failed", "intake", [("intake", "retry", 300, "boom")] * 2, finished=True)
    _run(t0, "running", "security_scan", [("intake", "ok", 200, None)], queued=True)
    _run(t0, "paused", "extraction", [], workflow="document")
    _run(t0, "cancelled", "intake", [], workflow="erasure", finished=True)
    body = _get(sign_in, since=t0.isoformat())
    assert body["summary"] == {
        "runs_by_status": {"running": 1, "paused": 1, "done": 1, "failed": 1, "rejected": 0, "cancelled": 1},
        "queued_jobs": 1,
    }
    (intake,) = [a for a in body["agents"] if a["step"] == "intake"]
    assert intake == {"workflow": "document", "step": "intake", "attempts": 4, "ok": 2, "retry": 2, "reject": 0,
                      "needs_review": 0, "approved": 0, "refused": 0, "avg_ms": 225, "max_ms": 300}


def test_filters_order_and_limit(sign_in) -> None:
    t0 = datetime(2096, 1, 1, tzinfo=UTC)
    first = _run(t0, "done", "explanation", [], finished=True)
    second = _run(t0 + timedelta(seconds=1), "failed", "intake", [], finished=True)
    third = _run(t0 + timedelta(seconds=2), "done", "notification", [], workflow="notification", finished=True)
    assert [r["run_id"] for r in _get(sign_in, since=t0.isoformat())["runs"]] == [third, second, first]
    assert [r["run_id"] for r in _get(sign_in, since=t0.isoformat(), status="done")["runs"]] == [third, first]
    assert [r["run_id"] for r in _get(sign_in, since=t0.isoformat(), workflow="notification")["runs"]] == [third]
    assert [r["run_id"] for r in _get(sign_in, since=t0.isoformat(), limit=1)["runs"]] == [third]
    # The status filter narrows the list but not the summary.
    assert _get(sign_in, since=t0.isoformat(), status="done")["summary"]["runs_by_status"]["failed"] == 1


def test_reading_changes_nothing(sign_in) -> None:
    t0 = datetime(2097, 1, 1, tzinfo=UTC)
    _run(t0, "running", "security_scan", [("intake", "ok", 10, None)], queued=True)

    def counts() -> tuple[int, ...]:
        with transaction() as s:
            return tuple(s.execute(select(func.count()).select_from(m)).scalar_one()
                         for m in (WorkflowRunRow, WorkflowStepRow, JobRow))

    before = counts()
    _get(sign_in)
    _get(sign_in, since=t0.isoformat())
    assert counts() == before


# --- the portal pane --------------------------------------------------------------------------


def test_pane_signed_out_goes_to_sign_in() -> None:
    resp = TestClient(app).get("/admin/workflows", follow_redirects=False)
    assert resp.status_code in (302, 303)
    assert resp.headers["location"].startswith("/login")


def test_pane_is_403_for_a_recruiter(sign_in) -> None:
    assert sign_in(TestClient(app)).get("/admin/workflows").status_code == 403


def test_support_admin_home_is_the_pane(sign_in) -> None:
    resp = sign_in(TestClient(app), ADMIN).get("/", follow_redirects=False)
    assert resp.headers["location"] == "/admin/workflows"


def test_pane_shows_colour_coded_steps_with_their_names(sign_in) -> None:
    t0 = datetime.now(UTC) - timedelta(minutes=5)
    run_id = _run(t0, "failed", "security_scan", [("intake", "ok", 100, None)] + [
        ("security_scan", "retry", 1500, "ScannerUnreachable: pane test")] * 3, finished=True)
    page = sign_in(TestClient(app), ADMIN).get("/admin/workflows", params={"window": "1h", "workflow": "document"})
    assert page.status_code == 200
    html = page.text
    assert run_id in html
    assert '<span class="badge ok">Passed</span>' in html
    assert '<span class="badge bad">Failed</span>' in html
    assert '<span class="badge idle">Not reached</span>' in html
    assert "3 attempts · 4.5 s" in html
    assert "ScannerUnreachable: pane test" in html
    assert SECRET not in html
    assert 'href="/admin/workflows"' in html  # the nav


def test_pane_ignores_a_bad_filter_value(sign_in) -> None:
    page = sign_in(TestClient(app), ADMIN).get("/admin/workflows",
                                               params={"workflow": "nope", "status": "x", "window": "forever"})
    assert page.status_code == 200
    assert '<option value="24h" selected>' in page.text
