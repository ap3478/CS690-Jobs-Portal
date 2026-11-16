"""Storage alert emails (docs/design/S-8.md R6, A-14). No acceptance criterion covers them (A-14
is a team decision); these are the build task's tests."""
from __future__ import annotations

import smtplib
import threading
from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import delete

from jobsboard import settings, storage_alerts
from jobsboard.adapters import mail
from jobsboard.adapters.mail import FakeMailer, SmtpMailer
from jobsboard.api import app, get_clock, get_mailer
from jobsboard.db.engine import transaction
from jobsboard.settings import mail_settings
from jobsboard.storage_alerts import StorageAlertRow

ALEX = "applicant.us@example.com"
T0 = datetime(2026, 11, 16, 9, 0, tzinfo=UTC)


@pytest.fixture(autouse=True)
def fresh_alert_state():
    with transaction() as s:
        s.execute(delete(StorageAlertRow))
    yield
    with transaction() as s:
        s.execute(delete(StorageAlertRow))


@pytest.fixture
def env(sign_in, new_application, tmp_path, monkeypatch):
    """A recipient, a fake mailer, a controllable clock, and storage in a temporary folder."""
    monkeypatch.setenv("JOBSBOARD_STORAGE_DIR", str(tmp_path))
    monkeypatch.setenv("ALERT_EMAIL_TO", "alerts@example.com")
    mailer, clock = FakeMailer(), {"t": T0}
    app.dependency_overrides[get_mailer] = lambda: mailer
    app.dependency_overrides[get_clock] = lambda: (lambda: clock["t"])
    _, application_id = new_application(ALEX)
    yield {"app_id": application_id, "alex": sign_in(TestClient(app), ALEX), "mailer": mailer, "clock": clock,
           "monkeypatch": monkeypatch}
    app.dependency_overrides.pop(get_mailer, None)
    app.dependency_overrides.pop(get_clock, None)


def _upload(env, size: int, name: str = "resume.pdf"):
    return env["alex"].post(f"/applications/{env['app_id']}/documents",
                            files={"file": (name, b"%PDF-" + b"x" * (size - 5), "application/pdf")})


# --- through the upload endpoint ----------------------------------------------------------------


def test_storage_full_still_answers_507_and_emails_once_an_hour(env):
    env["monkeypatch"].setenv("JOBSBOARD_STORAGE_MAX_BYTES", "1000")
    resp = _upload(env, 1001)
    assert (resp.status_code, resp.json()) == (507, {"detail": {"error": "storage_full"}})
    assert [(to, subject) for to, subject, _ in env["mailer"].sent] == [
        ("alerts@example.com", "Jobs board storage is full")]

    env["clock"]["t"] = T0 + timedelta(minutes=59)
    assert _upload(env, 1001).status_code == 507
    assert len(env["mailer"].sent) == 1  # throttled

    env["clock"]["t"] = T0 + timedelta(hours=1)
    assert _upload(env, 1001).status_code == 507
    assert len(env["mailer"].sent) == 2


def test_crossing_80_percent_warns_once_a_day(env):
    env["monkeypatch"].setenv("JOBSBOARD_STORAGE_MAX_BYTES", "10000")
    assert _upload(env, 7900).status_code == 202  # 79%: no warning
    assert env["mailer"].sent == []
    assert _upload(env, 200).status_code == 202  # 81%
    (to, subject, body), = env["mailer"].sent
    assert subject == "Jobs board storage is 81% full"
    assert "Used: 8100 bytes" in body and "Cap:  10000 bytes" in body

    env["clock"]["t"] = T0 + timedelta(hours=23, minutes=59)
    assert _upload(env, 100).status_code == 202
    assert len(env["mailer"].sent) == 1
    env["clock"]["t"] = T0 + timedelta(hours=24)
    assert _upload(env, 100).status_code == 202
    assert len(env["mailer"].sent) == 2


def test_emails_hold_no_personal_data(env):
    env["monkeypatch"].setenv("JOBSBOARD_STORAGE_MAX_BYTES", "1000")
    _upload(env, 1001, name="Alex_Applicant_resume.pdf")
    _, subject, body = env["mailer"].sent[0]
    for secret in ("Alex", "Alex_Applicant_resume.pdf", ALEX, env["app_id"]):
        assert secret not in subject and secret not in body
    assert "Free: 1000 bytes" in body  # the upload did not fit in the space left


def test_no_recipient_means_no_email_and_the_upload_is_unaffected(env):
    real_get_value = settings.get_value  # ignore any ALERT_EMAIL_TO in a local .env too
    env["monkeypatch"].setattr(settings, "get_value",
                               lambda name: None if name == "ALERT_EMAIL_TO" else real_get_value(name))
    env["monkeypatch"].setenv("JOBSBOARD_STORAGE_MAX_BYTES", "1000")
    assert _upload(env, 1001).status_code == 507
    assert env["mailer"].sent == []


def test_a_broken_mail_server_does_not_change_the_answer(env, caplog):
    env["mailer"].fail = True
    env["monkeypatch"].setenv("JOBSBOARD_STORAGE_MAX_BYTES", "1000")
    assert _upload(env, 1001).status_code == 507
    assert "could not be emailed" in caplog.text


# --- the claim (one sender at a time) -----------------------------------------------------------


def test_only_one_of_two_simultaneous_alerts_is_sent(monkeypatch):
    monkeypatch.setenv("ALERT_EMAIL_TO", "alerts@example.com")
    mailer, results = FakeMailer(), []
    barrier = threading.Barrier(2)

    def fire():
        barrier.wait()
        results.append(storage_alerts.on_storage_full(10, 10, mailer=mailer, now=T0))

    threads = [threading.Thread(target=fire) for _ in range(2)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert sorted(results) == [False, True]
    assert len(mailer.sent) == 1


def test_warning_and_full_are_throttled_separately(monkeypatch):
    monkeypatch.setenv("ALERT_EMAIL_TO", "alerts@example.com")
    mailer = FakeMailer()
    assert storage_alerts.after_upload(85, 100, mailer=mailer, now=T0)
    assert storage_alerts.on_storage_full(100, 100, mailer=mailer, now=T0)
    assert [s for _, s, _ in mailer.sent] == ["Jobs board storage is 85% full", "Jobs board storage is full"]


# --- SmtpMailer ---------------------------------------------------------------------------------


class FakeSMTP:
    calls: list = []

    def __init__(self, host, port, timeout):
        FakeSMTP.calls.append(("connect", host, port, timeout))

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def starttls(self, context=None):
        FakeSMTP.calls.append(("starttls",))

    def login(self, user, password):
        FakeSMTP.calls.append(("login", user, password))

    def send_message(self, msg):
        FakeSMTP.calls.append(("send", msg["From"], msg["To"], msg["Subject"], msg.get_content()))


@pytest.mark.parametrize(("extra", "expected"), [
    ({}, []),
    ({"SMTP_USER": "ops", "SMTP_PASSWORD": "pw", "SMTP_STARTTLS": "true"}, [("starttls",), ("login", "ops", "pw")]),
])
def test_smtp_mailer_builds_the_message_and_logs_in_only_when_set(monkeypatch, extra, expected):
    for name in ("SMTP_USER", "SMTP_PASSWORD", "SMTP_STARTTLS"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("SMTP_HOST", "mail.example.com")
    monkeypatch.setenv("SMTP_PORT", "2525")
    monkeypatch.setenv("SMTP_FROM", "jobs@example.com")
    for k, v in extra.items():
        monkeypatch.setenv(k, v)
    FakeSMTP.calls = []
    monkeypatch.setattr(mail.smtplib, "SMTP", FakeSMTP)

    SmtpMailer(mail_settings()).send("alerts@example.com", "Subject line", "Body text")

    assert FakeSMTP.calls[0] == ("connect", "mail.example.com", 2525, mail.TIMEOUT_SECONDS)
    assert FakeSMTP.calls[1:-1] == expected
    assert FakeSMTP.calls[-1] == ("send", "jobs@example.com", "alerts@example.com", "Subject line", "Body text\n")


def test_the_mailer_raises_smtp_errors_for_the_caller_to_log():
    with pytest.raises(smtplib.SMTPException):
        FakeMailer(fail=True).send("a@example.com", "s", "b")

