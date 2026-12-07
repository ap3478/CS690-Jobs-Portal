"""The three entry points no other test ran: the worker process (`python -m jobsboard.worker`), the
HR admin command (`python -m jobsboard.users`) and the logging set-up they both call.

Each test calls the real `main()` or function. Only what would block or reach outside the process
is replaced: the job queue and `time.sleep` for the worker, the password prompt for the admin
command. The admin command writes to the real test database.
"""
from __future__ import annotations

import logging
import uuid

import pytest

from conftest import TEST_PASSWORD
from jobsboard import logging_setup, users, worker
from jobsboard.auth.admin import get_user_by_email
from jobsboard.auth.passwords import verify_password
from jobsboard.db.engine import transaction

# --- python -m jobsboard.users ---------------------------------------------------------------


def _email() -> str:
    return f"cli-{uuid.uuid4().hex[:8]}@example.com"


@pytest.fixture
def prompt(monkeypatch):
    """Answer the two password prompts with the given values, in order."""
    def answer(*values: str) -> list[str]:
        asked: list[str] = []
        it = iter(values)

        def fake_getpass(text: str) -> str:
            asked.append(text)
            return next(it)
        monkeypatch.setattr(users.getpass, "getpass", fake_getpass)
        return asked
    return answer


def _user(email: str):
    with transaction() as s:
        u = get_user_by_email(s, email)
        return None if u is None else (u.role, u.office_id, u.manager_id, u.password_hash, u.id)


def test_users_add_creates_the_account_with_a_prompted_password(prompt, capsys) -> None:
    email = _email()
    asked = prompt(TEST_PASSWORD, TEST_PASSWORD)
    code = users.main(["add", "--email", email, "--name", "CLI Person", "--role", "applicant",
                       "--office", "uk-lon"])
    assert code == 0 and capsys.readouterr().out.strip() == "done"
    assert asked == ["New password: ", "Repeat password: "]
    role, office, manager, pw_hash, _ = _user(email)
    assert (role, office, manager) == ("applicant", "uk-lon", None)
    assert verify_password(pw_hash, TEST_PASSWORD)


def test_users_add_links_the_manager_by_email(prompt) -> None:
    manager, report = _email(), _email()
    prompt(TEST_PASSWORD, TEST_PASSWORD)
    assert users.main(["add", "--email", manager, "--name", "M", "--role", "hiring_manager",
                       "--office", "us-nyc"]) == 0
    prompt(TEST_PASSWORD, TEST_PASSWORD)
    assert users.main(["add", "--email", report, "--name", "R", "--role", "applicant",
                       "--office", "us-nyc", "--manager-email", manager]) == 0
    assert _user(report)[2] == _user(manager)[4]


@pytest.mark.parametrize("first, second, message", [
    (TEST_PASSWORD, TEST_PASSWORD + "x", "the passwords do not match"),
    ("short", "short", "password must be at least"),
])
def test_users_add_refuses_a_bad_password_and_creates_nothing(prompt, capsys, first, second,
                                                              message) -> None:
    email = _email()
    prompt(first, second)
    code = users.main(["add", "--email", email, "--name", "X", "--role", "applicant",
                       "--office", "us-nyc"])
    assert code == 1
    assert message in capsys.readouterr().err
    assert _user(email) is None


@pytest.mark.parametrize("extra, message", [
    (["--office", "xx-nowhere"], "unknown office: xx-nowhere"),
    (["--office", "us-nyc", "--manager-email", "nobody@example.com"], "unknown manager"),
])
def test_users_add_refuses_an_unknown_office_or_manager(prompt, capsys, extra, message) -> None:
    email = _email()
    prompt(TEST_PASSWORD, TEST_PASSWORD)
    assert users.main(["add", "--email", email, "--name", "X", "--role", "applicant", *extra]) == 1
    assert message in capsys.readouterr().err
    assert _user(email) is None


def test_users_add_refuses_a_second_account_with_the_same_email(prompt, capsys) -> None:
    email = _email()
    prompt(TEST_PASSWORD, TEST_PASSWORD)
    assert users.main(["add", "--email", email, "--name", "A", "--role", "applicant",
                       "--office", "us-nyc"]) == 0
    prompt(TEST_PASSWORD, TEST_PASSWORD)
    assert users.main(["add", "--email", email.upper(), "--name", "B", "--role", "recruiter",
                       "--office", "us-nyc"]) == 1
    assert "already exists" in capsys.readouterr().err
    assert _user(email)[0] == "applicant"


def test_users_set_password_changes_the_hash(prompt) -> None:
    email = _email()
    prompt(TEST_PASSWORD, TEST_PASSWORD)
    users.main(["add", "--email", email, "--name", "P", "--role", "applicant", "--office", "us-nyc"])
    new = TEST_PASSWORD + "-changed"
    prompt(new, new)
    assert users.main(["set-password", "--email", email]) == 0
    pw_hash = _user(email)[3]
    assert verify_password(pw_hash, new) and not verify_password(pw_hash, TEST_PASSWORD)


def test_users_set_password_for_an_unknown_user_fails(prompt, capsys) -> None:
    prompt(TEST_PASSWORD, TEST_PASSWORD)
    assert users.main(["set-password", "--email", _email()]) == 1
    assert "unknown user" in capsys.readouterr().err


def test_users_move_office_moves_the_employee_without_a_prompt(prompt, monkeypatch) -> None:
    email = _email()
    prompt(TEST_PASSWORD, TEST_PASSWORD)
    users.main(["add", "--email", email, "--name", "O", "--role", "applicant", "--office", "us-nyc"])
    monkeypatch.setattr(users.getpass, "getpass", lambda _t: pytest.fail("move-office prompted"))
    assert users.main(["move-office", "--email", email, "--office", "ie-dub"]) == 0
    assert _user(email)[1] == "ie-dub"


def test_users_move_office_to_an_unknown_office_changes_nothing(prompt, capsys) -> None:
    email = _email()
    prompt(TEST_PASSWORD, TEST_PASSWORD)
    users.main(["add", "--email", email, "--name", "O", "--role", "applicant", "--office", "us-nyc"])
    assert users.main(["move-office", "--email", email, "--office", "xx-nowhere"]) == 1
    assert "unknown office" in capsys.readouterr().err
    assert _user(email)[1] == "us-nyc"


@pytest.mark.parametrize("argv", [
    [],
    ["add", "--email", "a@example.com"],
    ["add", "--email", "a@example.com", "--name", "A", "--role", "boss", "--office", "us-nyc"],
])
def test_users_rejects_bad_arguments_before_prompting(prompt, argv) -> None:
    asked = prompt()
    with pytest.raises(SystemExit) as exc:
        users.main(argv)
    assert exc.value.code == 2 and asked == []


# --- logging set-up ---------------------------------------------------------------------------


@pytest.fixture
def clean_logger(monkeypatch):
    """Run against a 'jobsboard' logger with no handlers, and put the old state back after."""
    logger = logging.getLogger("jobsboard")
    saved = (list(logger.handlers), logger.level)
    logger.handlers = []
    monkeypatch.delenv("LOG_LEVEL", raising=False)
    monkeypatch.setattr(logging_setup, "get_value", lambda name: None)
    yield logger
    logger.handlers, logger.level = saved[0], saved[1]


def test_configure_adds_one_stderr_handler_at_info_by_default(clean_logger) -> None:
    logging_setup.configure()
    handlers = [h for h in clean_logger.handlers if h.get_name() == "jobsboard-stderr"]
    assert len(handlers) == 1 and clean_logger.level == logging.INFO
    assert handlers[0].formatter._fmt == logging_setup.FORMAT


def test_configure_twice_adds_no_second_handler(clean_logger) -> None:
    logging_setup.configure()
    logging_setup.configure()
    assert len(clean_logger.handlers) == 1


@pytest.mark.parametrize("value, level", [
    (" debug ", logging.DEBUG), ("WARNING", logging.WARNING), ("not-a-level", logging.INFO),
])
def test_configure_takes_the_level_from_log_level(clean_logger, monkeypatch, value, level) -> None:
    monkeypatch.setattr(logging_setup, "get_value", lambda name: value if name == "LOG_LEVEL" else None)
    logging_setup.configure()
    assert clean_logger.level == level


def test_configured_lines_reach_stderr_with_the_format(clean_logger, capsys) -> None:
    logging_setup.configure()
    logging.getLogger("jobsboard.worker").info("hello from the worker")
    err = capsys.readouterr().err
    assert " INFO jobsboard.worker: hello from the worker" in err


# --- python -m jobsboard.worker ---------------------------------------------------------------


def test_worker_id_is_host_and_process() -> None:
    import os
    import socket
    assert worker.worker_id() == f"{socket.gethostname()}:{os.getpid()}"


def test_run_once_without_workflows_claims_nothing(monkeypatch) -> None:
    monkeypatch.setattr(worker, "registered_names", lambda: [])
    monkeypatch.setattr(worker, "claim_job", lambda *a, **k: pytest.fail("claimed with no workflows"))
    assert worker.run_once("w1", ctx=object()) is False


def test_run_once_with_no_due_job_returns_false(monkeypatch) -> None:
    seen = {}
    monkeypatch.setattr(worker, "registered_names", lambda: ["document"])

    def claim(wid, workflows):
        seen.update(wid=wid, workflows=workflows)
        return None
    monkeypatch.setattr(worker, "claim_job", claim)
    monkeypatch.setattr(worker, "execute_job", lambda *a, **k: pytest.fail("ran without a job"))
    assert worker.run_once("w1", ctx=object()) is False
    assert seen == {"wid": "w1", "workflows": ["document"]}


def test_run_once_runs_the_claimed_job_with_the_context(monkeypatch) -> None:
    ctx, job, ran = object(), object(), []
    monkeypatch.setattr(worker, "registered_names", lambda: ["document", "erasure"])
    monkeypatch.setattr(worker, "claim_job", lambda wid, workflows: job)
    monkeypatch.setattr(worker, "execute_job", lambda claimed, ctx: ran.append((claimed, ctx)))
    assert worker.run_once("w1", ctx=ctx) is True
    assert ran == [(job, ctx)]


def test_the_worker_registers_its_three_workflows() -> None:
    from jobsboard.orchestrator.workflows import registered_names
    names = set(registered_names())
    assert len(names) >= 3


@pytest.fixture
def checks(monkeypatch):
    calls: list[str] = []
    monkeypatch.setattr(worker, "check_retention", lambda now: calls.append("retention"))
    monkeypatch.setattr(worker, "check_deadlines",
                        lambda now, mailer: calls.append(f"deadline:{mailer}"))
    return calls


def test_periodic_checks_run_both_at_start_then_each_on_its_own_interval(checks, monkeypatch) -> None:
    monkeypatch.setattr(worker.settings, "RETENTION_CHECK_SECONDS", 3600)
    pc = worker.PeriodicChecks(mailer="m")
    pc.run_due(1000.0)
    assert checks == ["retention", "deadline:m"]
    pc.run_due(1059.0)
    assert checks == ["retention", "deadline:m"]
    pc.run_due(1060.0)
    assert checks[-1] == "deadline:m" and checks.count("retention") == 1
    pc.run_due(4600.0)
    assert checks.count("retention") == 2


def test_a_failing_check_is_logged_and_does_not_stop_the_other(monkeypatch, caplog) -> None:
    def boom(**_kw):
        raise RuntimeError("database away")
    calls = []
    monkeypatch.setattr(worker, "check_retention", boom)
    monkeypatch.setattr(worker, "check_deadlines", lambda now, mailer: calls.append("deadline"))
    with caplog.at_level(logging.ERROR, logger="jobsboard.worker"):
        worker.PeriodicChecks(mailer=None).run_due(0.0)
    assert calls == ["deadline"]
    assert "retention check failed" in caplog.text

    monkeypatch.setattr(worker, "check_retention", lambda now: None)
    monkeypatch.setattr(worker, "check_deadlines", lambda now, mailer: boom())
    caplog.clear()
    with caplog.at_level(logging.ERROR, logger="jobsboard.worker"):
        worker.PeriodicChecks(mailer=None).run_due(0.0)
    assert "erasure deadline check failed" in caplog.text


@pytest.fixture
def quiet_start(monkeypatch):
    """main()'s start-up without logging handlers, Tesseract or a real context."""
    started = []
    monkeypatch.setattr(logging_setup, "configure", lambda: started.append("logging"))
    import jobsboard.agents.extraction as extraction
    monkeypatch.setattr(extraction, "log_tesseract_version", lambda: started.append("tesseract"))
    monkeypatch.setattr(worker, "build_context", lambda: "ctx")
    return started


def test_main_once_runs_one_job_and_exits(quiet_start, monkeypatch) -> None:
    ran = []
    monkeypatch.setattr(worker, "run_once", lambda wid, ctx: ran.append((wid, ctx)) or True)
    monkeypatch.setattr(worker, "PeriodicChecks", lambda m: pytest.fail("--once ran the checks"))
    assert worker.main(["--once"]) == 0
    assert quiet_start == ["logging", "tesseract"]
    assert ran == [(worker.worker_id(), "ctx")]


def test_main_loop_runs_checks_then_jobs_and_sleeps_only_when_idle(quiet_start, monkeypatch) -> None:
    class Stop(Exception):
        pass
    results = iter([True, False])
    events = []

    class FakeChecks:
        def __init__(self, mailer):
            events.append(("mailer", mailer))

        def run_due(self, monotonic):
            events.append("checks")

    def fake_sleep(seconds):
        events.append(("sleep", seconds))
        raise Stop
    monkeypatch.setattr(worker, "build_mailer", lambda: "mailer")
    monkeypatch.setattr(worker, "PeriodicChecks", FakeChecks)
    monkeypatch.setattr(worker, "run_once", lambda wid, ctx: (events.append("job"), next(results))[1])
    monkeypatch.setattr(worker.time, "sleep", fake_sleep)
    with pytest.raises(Stop):
        worker.main(["--idle-seconds", "0.25"])
    assert events == [("mailer", "mailer"), "checks", "job", "checks", "job", ("sleep", 0.25)]


# --- run as `python -m …` ---------------------------------------------------------------------


@pytest.mark.parametrize("module, prog", [
    ("jobsboard.users", "python -m jobsboard.users"),
    ("jobsboard.worker", "python -m jobsboard.worker"),
])
def test_running_the_module_calls_main_and_exits_with_its_code(monkeypatch, capsys, module,
                                                               prog) -> None:
    import runpy
    import sys
    import warnings
    monkeypatch.setattr(sys, "argv", [prog, "--help"])
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)  # runpy: module already imported
        with pytest.raises(SystemExit) as exc:
            runpy.run_module(module, run_name="__main__")
    assert exc.value.code == 0
    assert capsys.readouterr().out.startswith(f"usage: {prog}")
