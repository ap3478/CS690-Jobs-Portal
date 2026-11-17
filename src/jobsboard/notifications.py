"""Herald's outbox and in-app notifications (docs/design/AG-8.md §4 to §6, S-5 §4). The texts are
fixed when written and never name the applicant to anyone else."""
from __future__ import annotations

import uuid
from datetime import UTC, datetime
from typing import Any

from sqlalchemy import BigInteger, DateTime, ForeignKey, Identity, String, Text, func, select
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, Session, mapped_column

import jobsboard.auth.models  # noqa: F401  (the users table)
from jobsboard.db.models import ApplicationRow, Base
from jobsboard.documents import REFUSAL_MESSAGES
from jobsboard.orchestrator.runner import start_in
from jobsboard.orchestrator.workflows import WorkflowKind

KINDS = ("applied", "new_application", "file_refused", "erasure_done", "stage_changed")


class NotificationEventRow(Base):
    __tablename__ = "notification_events"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    kind: Mapped[str] = mapped_column(String(20), nullable=False)
    application_id: Mapped[str | None] = mapped_column(
        String(32), ForeignKey("applications.application_id", ondelete="CASCADE"), index=True)
    user_id: Mapped[str | None] = mapped_column(String(32), ForeignKey("users.id", ondelete="CASCADE"))
    data: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)


class NotificationRow(Base):
    __tablename__ = "notifications"

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    event_id: Mapped[str] = mapped_column(
        String(32), ForeignKey("notification_events.id", ondelete="CASCADE"), nullable=False)
    user_id: Mapped[str] = mapped_column(String(32), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    application_id: Mapped[str | None] = mapped_column(
        String(32), ForeignKey("applications.application_id", ondelete="CASCADE"), index=True)
    kind: Mapped[str] = mapped_column(String(20), nullable=False)
    text: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)


def emit(
    s: Session,
    kind: str,
    *,
    application_id: str | None = None,
    user_id: str | None = None,
    data: dict[str, str],
) -> str:
    """AG-8 §4: record the event and queue its notification run in the caller's transaction (D1).
    Returns the event id."""
    if kind not in KINDS:
        raise ValueError(f"unknown notification kind: {kind!r}")
    import jobsboard.orchestrator.notification_workflow  # noqa: F401  (registers it, whoever emits)
    event_id = uuid.uuid4().hex
    s.add(NotificationEventRow(id=event_id, kind=kind, application_id=application_id, user_id=user_id,
                               data=dict(data)))
    s.flush()
    start_in(s, WorkflowKind.NOTIFICATION.value, event_id, now=lambda: datetime.now(UTC))
    return event_id


def text_for(kind: str, data: dict[str, str]) -> str:
    """AG-8 R3."""
    if kind == "applied":
        return f"Your application for {data['title']} was received."
    if kind == "new_application":
        return f"New application for {data['title']}."
    if kind == "file_refused":
        message = REFUSAL_MESSAGES.get(data.get("reason", ""), "file refused")
        return f"Your file {data['filename']} for {data['title']} was refused: {message}."
    if kind == "stage_changed":
        text = f"Your application for {data['title']} is now: {data['label']}."
        if data["stage"] == "Rejected":  # by the stage, not the label (AG-8 R3)
            if "last_label" in data:
                text += f" You reached: {data['last_label']}."
            text += f" For feedback, contact {data['contact_name']} ({data['contact_email']})."
        return text
    return f"Your erasure request {data['request_id']} is complete."


def notifications_for(s: Session, user_id: str) -> list[dict[str, Any]]:
    """S-5 §4: the user's own, newest first; none about an application being erased."""
    rows = s.execute(
        select(NotificationRow)
        .outerjoin(ApplicationRow, ApplicationRow.application_id == NotificationRow.application_id)
        .where(NotificationRow.user_id == user_id, ApplicationRow.erasure_requested_at.is_(None))
        .order_by(NotificationRow.created_at.desc(), NotificationRow.id.desc())
    ).scalars().all()
    return [{"notification_id": r.id, "kind": r.kind, "text": r.text,
             "created_at": r.created_at.astimezone(UTC).isoformat()} for r in rows]
