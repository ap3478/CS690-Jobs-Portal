"""Agent health: backend-design.md §3.4 (E9) and INV-17, with the defaults of ledger entry 95.

Written from the contract before the code. The clock is set far in the future, so the health
window holds only the attempts each test inserts. Jobs left behind by earlier tests would look
like a stuck queue at that time, so each test starts with an empty `jobs` table (the runs and
their steps are kept; no other test reads a job it did not create).
"""
from __future__ import annotations

import uuid
from collections.abc import Iterator
from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import delete, func, select

from jobsboard.adapters.clamav import ClamdScanner, ScannerUnavailable
from jobsboard.api import app, get_clock, get_scanner_ping
from jobsboard.db.engine import transaction
from jobsboard.orchestrator.health import agent_status
from jobsboard.orchestrator.models import JobRow, WorkflowRunRow, WorkflowStepRow
from jobsboard.settings import health_settings

ADMIN = "support.admin@example.com"
NOW = datetime(2099, 6, 1, 12, 0, tzinfo=UTC)
FUTURE = datetime(2090, 1, 1, tzinfo=UTC)


def _up() -> None:
    return None


def _unreachable() -> None:
    raise ScannerUnavailable("ConnectionRefusedError: [Errno 111] Connection refused")


@pytest.fixture(autouse=True)
def _isolated(tmp_path, monkeypatch) -> Iterator[None]:
    monkeypatch.setenv("JOBSBOARD_STORAGE_DIR", str(tmp_path))
    with transaction() as s:
        s.execute(delete(WorkflowRunRow).where(WorkflowRunRow.started_at >= FUTURE))
        s.execute(delete(JobRow))
    app.dependency_overrides[get_clock] = lambda: (lambda: NOW)
    app.dependency_overrides[get_scanner_ping] = lambda: _up
    yield
    app.dependency_overrides.pop(get_clock, None)
    app.dependency_overrides.pop(get_scanner_ping, None)
    with transaction() as s:
        s.execute(delete(WorkflowRunRow).where(WorkflowRunRow.started_at >= FUTURE))


def _attempts(step: str, statuses: list[str], *, workflow: str = "document", minutes_ago: int = 10) -> str:
    """One run with attempts of `step`, one second apart, ending `minutes_ago` before NOW."""
    run_id = uuid.uuid4().hex
    t = NOW - timedelta(minutes=minutes_ago, seconds=len(statuses))
    with transaction() as s:
        s.add(WorkflowRunRow(id=run_id, workflow=workflow, subject_id="health-test", status="running",
                             current_step=step, started_at=t))
        s.flush()
        for n, status in enumerate(statuses, start=1):
            s.add(WorkflowStepRow(run_id=run_id, step=step, attempt=n, status=status, input_hash="0" * 64,
                                  output=None, error=None if status == "ok" else "boom",
                                  started_at=t, finished_at=t + timedelta(milliseconds=500)))
            t += timedelta(seconds=1)
    return run_id


def _job(run_id: str, step: str, *, waited: timedelta, locked_until: datetime | None = None) -> None:
    with transaction() as s:
        s.add(JobRow(run_id=run_id, step=step, run_after=NOW - waited, attempts=0,
                     locked_by="w1" if locked_until else None, locked_until=locked_until))


def _health(sign_in) -> dict:
    resp = sign_in(TestClient(app), ADMIN).get("/admin/health")
    assert resp.status_code == 200, resp.text
    return resp.json()


def _agent(body: dict, step: str, workflow: str = "document") -> dict:
    (row,) = [a for a in body["agents"] if a["step"] == step and a["workflow"] == workflow]
    return row


def _dep(body: dict, name: str) -> dict:
    (row,) = [d for d in body["dependencies"] if d["name"] == name]
    return row


# --- who may read it (INV-17) -----------------------------------------------------------------


def test_signed_out_gets_401() -> None:
    resp = TestClient(app).get("/admin/health")
    assert resp.status_code == 401
    assert resp.json() == {"detail": {"error": "not_signed_in"}}


@pytest.mark.parametrize("email", ["recruiter.us@example.com", "manager.us@example.com", "applicant.us@example.com"])
def test_ac37_other_roles_get_403(sign_in, email: str) -> None:
    resp = sign_in(TestClient(app), email).get("/admin/health")
    assert resp.status_code == 403
    assert resp.json() == {"detail": {"error": "forbidden"}}


def test_reading_health_changes_nothing(sign_in) -> None:
    run_id = _attempts("intake", ["ok"])
    _job(run_id, "security_scan", waited=timedelta(minutes=1))

    def counts() -> tuple[int, ...]:
        with transaction() as s:
            return tuple(s.execute(select(func.count()).select_from(m)).scalar_one()
                         for m in (WorkflowRunRow, WorkflowStepRow, JobRow))

    before = counts()
    _health(sign_in)
    assert counts() == before


# --- shape and dependencies --------------------------------------------------------------------


def test_everything_quiet_is_healthy_with_idle_agents(sign_in) -> None:
    body = _health(sign_in)
    assert body["checked_at"] == NOW.isoformat()
    assert body["overall"] == "healthy"
    assert [d["name"] for d in body["dependencies"]] == ["database", "scanner", "storage", "worker", "llm"]
    assert {d["name"]: d["status"] for d in body["dependencies"]} == {
        "database": "up", "scanner": "up", "storage": "up", "worker": "up", "llm": "not_configured"}
    document = [a["step"] for a in body["agents"] if a["workflow"] == "document"]
    assert document == ["intake", "security_scan", "extraction", "compliance", "skill_extraction", "scoring",
                        "explanation"]
    assert {a["status"] for a in body["agents"]} == {"idle"}
    scan = _agent(body, "security_scan")
    assert scan["depends_on"] == ["scanner", "storage"]
    assert scan["attempts_last_window"] == 0 and scan["failure_rate"] is None


def test_ac36_scanner_down_takes_the_security_scan_down(sign_in) -> None:
    app.dependency_overrides[get_scanner_ping] = lambda: _unreachable
    body = _health(sign_in)
    assert _dep(body, "scanner")["status"] == "down"
    assert "Connection refused" in _dep(body, "scanner")["detail"]
    scan = _agent(body, "security_scan")
    assert scan["status"] == "down" and scan["reason"] == "Needs scanner, which is down"
    assert _agent(body, "intake")["status"] == "idle"
    assert body["overall"] == "down"


def test_storage_near_and_at_the_limit(sign_in, tmp_path, monkeypatch) -> None:
    (tmp_path / "uploads").mkdir()
    (tmp_path / "uploads" / "f").write_bytes(b"x" * 85)
    monkeypatch.setenv("JOBSBOARD_STORAGE_MAX_BYTES", "100")
    body = _health(sign_in)
    assert _dep(body, "storage") == {"name": "storage", "status": "degraded", "detail": "85% of the limit used"}
    assert _agent(body, "intake")["status"] == "degraded"
    (tmp_path / "uploads" / "g").write_bytes(b"x" * 15)
    body = _health(sign_in)
    assert _dep(body, "storage")["status"] == "down"
    assert _agent(body, "extraction")["status"] == "down"


def test_a_due_job_nobody_claims_means_the_worker_is_down(sign_in) -> None:
    run_id = _attempts("intake", ["ok"], minutes_ago=30)
    _job(run_id, "security_scan", waited=timedelta(minutes=6))
    body = _health(sign_in)
    assert _dep(body, "worker") == {"name": "worker", "status": "down",
                                    "detail": "A due job has waited 6 min unclaimed"}
    scan = _agent(body, "security_scan")
    assert scan["status"] == "degraded" and scan["oldest_due_seconds"] == 360
    assert body["overall"] == "down"


def test_a_short_wait_is_fine_and_an_expired_lock_is_degraded(sign_in) -> None:
    first = _attempts("intake", ["ok"])
    _job(first, "security_scan", waited=timedelta(minutes=2))
    body = _health(sign_in)
    assert _dep(body, "worker")["status"] == "up"
    assert _agent(body, "security_scan")["status"] == "healthy"
    second = _attempts("intake", ["ok"])
    _job(second, "security_scan", waited=timedelta(minutes=1), locked_until=NOW - timedelta(seconds=1))
    assert _dep(_health(sign_in), "worker") == {"name": "worker", "status": "degraded",
                                                "detail": "1 claimed job is past the lock time"}


# --- agent rules -------------------------------------------------------------------------------


def test_five_failures_in_a_row_is_down(sign_in) -> None:
    _attempts("extraction", ["ok"], minutes_ago=50)
    _attempts("extraction", ["retry"] * 5, minutes_ago=5)
    row = _agent(_health(sign_in), "extraction")
    assert row["status"] == "down" and row["reason"] == "The last 5 attempts all failed"
    assert row["attempts_last_window"] == 6
    assert row["failure_rate"] == pytest.approx(5 / 6, abs=0.001)


def test_a_fifth_of_attempts_failing_is_degraded(sign_in) -> None:
    _attempts("scoring", ["ok", "ok", "ok", "ok", "retry"])
    row = _agent(_health(sign_in), "scoring")
    assert row["status"] == "degraded"
    assert row["reason"] == "1 of 5 attempts failed in the last 60 min"
    assert row["failure_rate"] == 0.2


def test_mostly_passing_is_healthy_and_shows_the_last_success(sign_in) -> None:
    _attempts("compliance", ["ok"] * 9 + ["retry"])
    row = _agent(_health(sign_in), "compliance")
    assert row["status"] == "healthy" and row["reason"] == "10 attempts, 1 failed"
    assert row["last_success_at"] is not None
    assert datetime.fromisoformat(row["last_success_at"]) < NOW


def test_attempts_older_than_the_window_do_not_count(sign_in) -> None:
    _attempts("explanation", ["retry"] * 5, minutes_ago=90)
    row = _agent(_health(sign_in), "explanation")
    assert row["status"] == "idle" and row["attempts_last_window"] == 0


def test_rejects_are_answers_not_failures(sign_in) -> None:
    _attempts("intake", ["reject"] * 5)
    assert _agent(_health(sign_in), "intake")["status"] == "healthy"


def test_thresholds_come_from_settings(monkeypatch) -> None:
    monkeypatch.setenv("HEALTH_DOWN_AFTER_FAILURES", "2")
    monkeypatch.setenv("HEALTH_DEGRADED_FAILURE_RATE", "0.5")
    cfg = health_settings()
    assert agent_status(attempts=["retry", "retry", "ok"], due_wait_seconds=None, dependencies={}, depends_on=(),
                        cfg=cfg) == ("down", "The last 2 attempts all failed")
    assert agent_status(attempts=["ok", "retry", "ok"], due_wait_seconds=None, dependencies={}, depends_on=(),
                        cfg=cfg)[0] == "healthy"


def test_defaults() -> None:
    cfg = health_settings()
    assert (cfg.window_minutes, cfg.down_after_failures, cfg.degraded_failure_rate, cfg.max_queue_wait_seconds,
            cfg.ping_timeout_seconds) == (60, 5, 0.2, 300, 2.0)


# --- the ClamAV ping ---------------------------------------------------------------------------


class _Client:
    def __init__(self, reply: object) -> None:
        self.reply = reply

    def ping(self) -> object:
        if isinstance(self.reply, Exception):
            raise self.reply
        return self.reply


def test_ping_accepts_pong_and_refuses_anything_else() -> None:
    ClamdScanner("h", 1, client=_Client("PONG")).ping()
    with pytest.raises(ScannerUnavailable):
        ClamdScanner("h", 1, client=_Client("NOPE")).ping()
    with pytest.raises(ScannerUnavailable):
        ClamdScanner("h", 1, client=_Client(ConnectionRefusedError("refused"))).ping()


# --- the portal pane ---------------------------------------------------------------------------


def test_pane_shows_agent_health_at_the_top(sign_in) -> None:
    app.dependency_overrides[get_scanner_ping] = lambda: _unreachable
    html = sign_in(TestClient(app), ADMIN).get("/admin/workflows").text
    assert html.index("Agent health") < html.index("Runs by status")
    assert '<span class="badge bad">Down</span>' in html
    assert "Needs scanner, which is down" in html
    assert "Not configured" in html
