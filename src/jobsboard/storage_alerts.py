"""Storage alert emails (S-8 R6, A-14).

- `on_storage_full`: an upload was refused with StorageFull -> "full" email, at most once an hour.
- `after_upload`: an upload was stored and storage is now at STORAGE_WARN_PERCENT (80) or more of
  its cap -> "warning" email, at most once a day.

Each alert first claims its time slot with one atomic statement and sends only if the claim
succeeded, so two uploads at once cannot both send. A failed send is logged and keeps the slot,
so a broken mail server is not hit on every upload. Emails hold only numbers: no names,
filenames or resume content. The upload's answer never depends on any of this.
"""
from __future__ import annotations

import logging
from datetime import datetime, timedelta

from sqlalchemy import DateTime, String
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Mapped, Session, mapped_column

from jobsboard.adapters.mail import Mailer
from jobsboard.db.engine import transaction
from jobsboard.db.models import Base
from jobsboard.settings import mail_settings

log = logging.getLogger(__name__)

WINDOWS = {"full": timedelta(hours=1), "warning": timedelta(hours=24)}


class StorageAlertRow(Base):
    __tablename__ = "storage_alerts"

    kind: Mapped[str] = mapped_column(String(8), primary_key=True)
    last_sent_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


def claim(s: Session, kind: str, now: datetime) -> bool:
    """True if this alert may be sent now; records `now` as its last sending time."""
    stmt = insert(StorageAlertRow).values(kind=kind, last_sent_at=now)
    stmt = stmt.on_conflict_do_update(
        index_elements=[StorageAlertRow.kind],
        set_={"last_sent_at": now},
        where=StorageAlertRow.last_sent_at <= now - WINDOWS[kind],
    ).returning(StorageAlertRow.kind)
    return s.execute(stmt).first() is not None


def message(kind: str, used: int, cap: int) -> tuple[str, str]:
    percent = 100 * used / cap if cap else 100.0
    mib = 1024 * 1024
    if kind == "full":
        subject = "Jobs board storage is full"
        lead = ("An upload was refused (HTTP 507) because it did not fit in the space left. Uploads that "
                "do not fit will keep being refused until space is freed or the cap is raised.")
    else:
        subject = f"Jobs board storage is {percent:.0f}% full"
        lead = "File storage is nearly full. Uploads will be refused once it reaches the cap."
    free = max(cap - used, 0)
    body = (f"{lead}\n\n"
            f"Used: {used} bytes ({used / mib:.1f} MiB)\n"
            f"Free: {free} bytes ({free / mib:.1f} MiB)\n"
            f"Cap:  {cap} bytes ({cap / mib:.1f} MiB)\n"
            f"Full: {percent:.1f}%\n")
    return subject, body


def _alert(kind: str, used: int, cap: int, *, mailer: Mailer | None, now: datetime) -> bool:
    to = mail_settings().alert_to
    if not to or mailer is None:
        log.warning("storage alert %r not emailed: ALERT_EMAIL_TO is not set (%d of %d bytes)", kind, used, cap)
        return False
    with transaction() as s:
        if not claim(s, kind, now):
            return False
    subject, body = message(kind, used, cap)
    try:
        mailer.send(to, subject, body)
    except Exception:  # noqa: BLE001 - a failed email must never change the upload's answer
        log.exception("storage alert %r could not be emailed", kind)
        return False
    log.info("storage alert %r emailed", kind)
    return True


def on_storage_full(used: int, cap: int, *, mailer: Mailer | None, now: datetime) -> bool:
    return _alert("full", used, cap, mailer=mailer, now=now)


def after_upload(used: int, cap: int, *, mailer: Mailer | None, now: datetime) -> bool:
    if used * 100 < cap * mail_settings().warn_percent:
        return False
    return _alert("warning", used, cap, mailer=mailer, now=now)
