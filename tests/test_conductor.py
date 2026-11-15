"""Conductor rules R1 to R6 (docs/design/architecture.md §6) with dummy agents.

Plan v2 Phase 0 step 3. These are contract tests for the runner, not AC tests; AC-31 to
AC-33 are in tests/test_s18_workflow.py and wait for the real agents. Each test registers
its own uniquely named workflow, so tests never pick up each other's jobs.
"""
from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient
from pydantic import BaseModel
from sqlalchemy import select, text

from jobsboard import settings
from jobsboard.agents.base import AgentContext, AgentResult, AgentStatus
from jobsboard.db.engine import transaction
from jobsboard.db.models import ApplicationRow
from jobsboard.db.stores import SqlApplicationStore, application_exists
from jobsboard.orchestrator import runner
from jobsboard.orchestrator.models import JobRow, WorkflowRunRow, WorkflowStepRow
from jobsboard.orchestrator.workflows import Step, Workflow, register

# --- dummy agents and helpers ------------------------------------------------------------


class StepIn(BaseModel):
    subject_id: str
    earlier: list[str]  # names of the earlier steps whose outputs the Conductor passed in


class StepOut(BaseModel):
    step: str
    earlier: list[str]


class ScriptedAgent:
    """Returns the statuses in `script` in order, repeating the last one. "raise" makes it
    throw, as an unreachable service would. `on_run` lets a test act mid-step."""

    def __init__(self, name: str, *script: str, on_run=None) -> None:
        self.name = name
        self.script = list(script or ("ok",))
        self.calls: list[StepIn] = []
        self.on_run = on_run

    def run(self, input: StepIn, ctx: AgentContext) -> AgentResult[StepOut]:
        self.calls.append(input)
        if self.on_run:
            self.on_run(input)
        status = self.script.pop(0) if len(self.script) > 1 else self.script[0]
        if status == "raise":
            raise ConnectionError("scanner unavailable")
        st = AgentStatus(status)
        out = StepOut(step=self.name, earlier=input.earlier) if st is not AgentStatus.RETRY else None
        reason = None if st is AgentStatus.OK else f"{self.name} returned {status}"
        return AgentResult[StepOut](status=st, output=out, reason=reason)


def _build(subject_id: str, outputs) -> StepIn:
    return StepIn(subject_id=subject_id, earlier=sorted(outputs))


def make_workflow(*agents: ScriptedAgent) -> str:
    name = f"test-{uuid.uuid4().hex[:12]}"
    register(
        Workflow(
            name=name,
            steps=tuple(Step(a.name, a, _build) for a in agents),
            subject_exists=application_exists,
        )
    )
    return name


class FakeClock:
    def __init__(self) -> None:
        self.t = datetime(2026, 11, 16, 9, 0, tzinfo=UTC)

    def __call__(self) -> datetime:
        return self.t

    def advance(self, seconds: float) -> None:
        self.t += timedelta(seconds=seconds)


@pytest.fixture
def application_id() -> str:
    with transaction() as s:
        return SqlApplicationStore(s).create(f"posting-{uuid.uuid4().hex}", "applicant-1").application_id


def _run(run_id: str) -> WorkflowRunRow:
    with transaction() as s:
        return s.get(WorkflowRunRow, run_id)


def _steps(run_id: str) -> list[WorkflowStepRow]:
    with transaction() as s:
        return list(
            s.execute(
                select(WorkflowStepRow).where(WorkflowStepRow.run_id == run_id).order_by(WorkflowStepRow.id)
            ).scalars()
        )


def _job(run_id: str) -> JobRow | None:
    with transaction() as s:
        return s.execute(select(JobRow).where(JobRow.run_id == run_id)).scalar_one_or_none()


def _erase(application_id: str) -> None:
    with transaction() as s:
        s.delete(s.get(ApplicationRow, application_id))


# --- R1 order -----------------------------------------------------------------------------


def test_r1_steps_run_in_order_and_get_earlier_outputs(application_id):
    a, b, c = ScriptedAgent("a"), ScriptedAgent("b"), ScriptedAgent("c")
    run_id = runner.start(make_workflow(a, b, c), application_id)

    assert runner.run_inline(run_id) == "done"
    assert [x.earlier for x in a.calls + b.calls + c.calls] == [[], ["a"], ["a", "b"]]
    assert all(x.subject_id == application_id for x in a.calls + b.calls + c.calls)
    assert [(s.step, s.status) for s in _steps(run_id)] == [("a", "ok"), ("b", "ok"), ("c", "ok")]
    assert _run(run_id).finished_at is not None
    assert _job(run_id) is None


# --- R2 retry -----------------------------------------------------------------------------


def test_r2_three_failed_attempts_fail_the_run(application_id):
    a, scan, c = ScriptedAgent("a"), ScriptedAgent("scan", "raise"), ScriptedAgent("c")
    run_id = runner.start(make_workflow(a, scan, c), application_id)

    assert runner.run_inline(run_id) == "failed"
    attempts = [s for s in _steps(run_id) if s.step == "scan"]
    assert [s.attempt for s in attempts] == [1, 2, 3]
    assert all(s.status == "retry" for s in attempts)
    assert all(s.error == "ConnectionError: scanner unavailable" for s in attempts)
    run = _run(run_id)
    assert run.current_step == "scan"
    assert run.reason == "scan: ConnectionError: scanner unavailable"
    assert c.calls == []
    assert _job(run_id) is None  # the dead letter is the failed run, not a queued job


def test_r2_retry_waits_with_backoff_and_then_succeeds(application_id):
    clock = FakeClock()
    flaky = ScriptedAgent("flaky", "retry", "retry", "ok")
    name = make_workflow(flaky)
    run_id = runner.start(name, application_id, now=clock)

    def due_job():
        return runner.claim_job("w1", workflows=[name], now=clock)

    for wait in settings.STEP_BACKOFF_SECONDS:  # 10 s, then 60 s
        claimed = due_job()
        runner.execute_job(claimed, now=clock)
        assert _job(run_id).run_after == clock() + timedelta(seconds=wait)
        clock.advance(wait - 1)
        assert due_job() is None  # not due yet
        clock.advance(1)

    runner.execute_job(due_job(), now=clock)
    assert _run(run_id).status == "done"
    assert [s.status for s in _steps(run_id)] == ["retry", "retry", "ok"]


# --- R3 reject ----------------------------------------------------------------------------


def test_r3_reject_ends_the_run_with_its_reason(application_id):
    a, b = ScriptedAgent("a", "reject"), ScriptedAgent("b")
    run_id = runner.start(make_workflow(a, b), application_id)

    assert runner.run_inline(run_id) == "rejected"
    assert _run(run_id).reason == "a: a returned reject"
    assert b.calls == []
    assert [s.attempt for s in _steps(run_id)] == [1]  # a rejection is never retried


# --- R4 review ----------------------------------------------------------------------------


def test_r4_needs_review_pauses_and_approval_continues(application_id):
    a, review, c = ScriptedAgent("a"), ScriptedAgent("review", "needs_review"), ScriptedAgent("c")
    run_id = runner.start(make_workflow(a, review, c), application_id)

    assert runner.run_inline(run_id) == "paused"
    assert _run(run_id).current_step == "review"
    assert c.calls == []

    runner.approve(run_id, reviewer="recruiter-1")
    assert runner.run_inline(run_id) == "done"
    assert len(review.calls) == 1  # approval does not re-run the step
    assert c.calls[0].earlier == ["a", "review"]  # the approved output is passed on
    approved = next(s for s in _steps(run_id) if s.step == "review")
    assert (approved.status, approved.reviewed_by) == ("approved", "recruiter-1")


def test_r4_refusal_ends_the_run(application_id):
    review, c = ScriptedAgent("review", "needs_review"), ScriptedAgent("c")
    run_id = runner.start(make_workflow(review, c), application_id)
    runner.run_inline(run_id)

    runner.refuse(run_id, reviewer="recruiter-1")
    assert _run(run_id).status == "rejected"
    assert _run(run_id).reason == "review: refused by reviewer"
    assert runner.run_inline(run_id) == "rejected"
    assert c.calls == []


def test_r4_only_a_paused_run_can_be_approved(application_id):
    run_id = runner.start(make_workflow(ScriptedAgent("a")), application_id)
    with pytest.raises(runner.RunNotPaused):
        runner.approve(run_id, reviewer="recruiter-1")
    with pytest.raises(runner.RunNotFound):
        runner.approve("no-such-run", reviewer="recruiter-1")


# --- R5 idempotency -----------------------------------------------------------------------


def test_r5_a_step_with_an_ok_result_is_not_run_again(application_id):
    a, b = ScriptedAgent("a"), ScriptedAgent("b")
    run_id = runner.start(make_workflow(a, b), application_id)
    runner.execute_job(runner.claim_job("w1", run_id=run_id))  # a is ok; b is queued

    # A worker that died after saving a's result but before moving the job on.
    with transaction() as s:
        s.execute(text("UPDATE jobs SET step = 'a' WHERE run_id = :r"), {"r": run_id})

    assert runner.run_inline(run_id) == "done"
    assert len(a.calls) == 1
    assert len(b.calls) == 1


# --- R6 erasure safety --------------------------------------------------------------------


def test_r6_run_is_cancelled_before_the_next_step_when_the_subject_is_gone(application_id):
    a, b = ScriptedAgent("a"), ScriptedAgent("b")
    run_id = runner.start(make_workflow(a, b), application_id)
    runner.execute_job(runner.claim_job("w1", run_id=run_id))

    _erase(application_id)
    assert runner.run_inline(run_id) == "cancelled"
    assert b.calls == []
    assert [s.step for s in _steps(run_id)] == ["a"]


def test_r6_nothing_is_recorded_when_the_subject_is_erased_mid_step(application_id):
    a = ScriptedAgent("a", on_run=lambda inp: _erase(inp.subject_id))
    b = ScriptedAgent("b")
    run_id = runner.start(make_workflow(a, b), application_id)

    assert runner.run_inline(run_id) == "cancelled"
    assert _steps(run_id) == []  # a's output, which could hold personal data, is not saved
    assert b.calls == []


def test_r6_paused_runs_are_cancelled_for_an_erased_subject(application_id):
    review = ScriptedAgent("review", "needs_review")
    run_id = runner.start(make_workflow(review, ScriptedAgent("c")), application_id)
    runner.run_inline(run_id)

    assert runner.cancel_runs_for_subject(application_id) == 1
    assert _run(run_id).status == "cancelled"
    with pytest.raises(runner.RunNotPaused):
        runner.approve(run_id, reviewer="recruiter-1")


# --- the queue ----------------------------------------------------------------------------


def test_a_locked_job_is_skipped_by_another_worker(application_id):
    name = make_workflow(ScriptedAgent("a"))
    first = runner.start(name, application_id)
    second = runner.start(name, application_id)

    with transaction() as holder:  # another worker mid-claim holds the first job's row
        holder.execute(
            select(JobRow).where(JobRow.run_id == first).with_for_update()
        ).scalar_one()
        claimed = runner.claim_job("w2", workflows=[name])
        assert claimed is not None and claimed.run_id == second


def test_a_claimed_job_is_reclaimable_after_its_lock_expires(application_id):
    clock = FakeClock()
    name = make_workflow(ScriptedAgent("a"))
    run_id = runner.start(name, application_id, now=clock)

    first = runner.claim_job("w1", workflows=[name], now=clock)
    assert first.run_id == run_id
    assert runner.claim_job("w2", workflows=[name], now=clock) is None

    clock.advance(settings.JOB_LOCK_SECONDS + 1)  # w1 died
    second = runner.claim_job("w2", workflows=[name], now=clock)
    assert second.run_id == run_id

    runner.execute_job(first, now=clock)  # w1 wakes up late: it no longer owns the job
    assert _steps(run_id) == []
    runner.execute_job(second, now=clock)
    assert _run(run_id).status == "done"


# --- workflow page (S-18) -------------------------------------------------------------------


def test_workflow_page_shows_each_attempt_and_the_error(application_id, sign_in):
    from jobsboard.api import app

    run_id = runner.start(make_workflow(ScriptedAgent("a"), ScriptedAgent("scan", "raise")), application_id)
    runner.run_inline(run_id)

    client = sign_in(TestClient(app))  # the workflow page is recruiter-only
    body = client.get(f"/applications/{application_id}/workflow").json()
    run = body["runs"][-1]
    assert run["run_id"] == run_id
    assert (run["status"], run["current_step"]) == ("failed", "scan")
    assert [(s["step"], s["attempt"], s["status"]) for s in run["steps"]] == [
        ("a", 1, "ok"),
        ("scan", 1, "retry"),
        ("scan", 2, "retry"),
        ("scan", 3, "retry"),
    ]
    assert run["steps"][-1]["error"] == "ConnectionError: scanner unavailable"
    assert "output" not in run["steps"][0]  # outputs can hold personal data

    missing = client.get(f"/applications/{uuid.uuid4().hex}/workflow")
    assert missing.status_code == 404
