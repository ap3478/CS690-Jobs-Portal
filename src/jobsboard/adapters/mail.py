"""Email adapter for storage alerts (S-8 R6, A-14). Python's built-in smtplib; no new dependency."""
from __future__ import annotations

import smtplib
import ssl
from dataclasses import dataclass, field
from email.message import EmailMessage
from typing import Protocol

from jobsboard.settings import MailSettings, mail_settings

TIMEOUT_SECONDS = 10


class Mailer(Protocol):
    def send(self, to: str, subject: str, body: str) -> None: ...


class SmtpMailer:
    def __init__(self, cfg: MailSettings) -> None:
        self.cfg = cfg

    def send(self, to: str, subject: str, body: str) -> None:
        msg = EmailMessage()
        msg["From"] = self.cfg.sender
        msg["To"] = to
        msg["Subject"] = subject
        msg.set_content(body)
        with smtplib.SMTP(self.cfg.host, self.cfg.port, timeout=TIMEOUT_SECONDS) as smtp:
            if self.cfg.starttls:
                smtp.starttls(context=ssl.create_default_context())
            if self.cfg.user:
                smtp.login(self.cfg.user, self.cfg.password or "")
            smtp.send_message(msg)


@dataclass
class FakeMailer:
    """Test double: records every email; `fail=True` makes `send` raise like a broken server."""

    fail: bool = False
    sent: list[tuple[str, str, str]] = field(default_factory=list)

    def send(self, to: str, subject: str, body: str) -> None:
        if self.fail:
            raise smtplib.SMTPException("fake mail server is down")
        self.sent.append((to, subject, body))


def build_mailer() -> Mailer:
    return SmtpMailer(mail_settings())
