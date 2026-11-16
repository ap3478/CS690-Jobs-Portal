"""S-9 right to erasure: requests, keyed hashes, and the worker's retention and deadline checks
(docs/design/S-9.md §4 to §6). Sweeper (agents/erasure.py) does the deleting."""
from __future__ import annotations

import hashlib
import hmac
import logging
import uuid
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from jobsboard import settings
from jobsboard.adapters.mail import Mailer
from jobsboard.auth.models import OfficeRow
from jobsboard.db.documents import documents_of
from jobsboard.db.engine import transaction
from jobsboard.db.erasure import ErasureRequestRow
from jobsboard.db.models import ApplicationRow
from jobsboard.db.postings import PostingRow
from jobsboard.orchestrator.models import RunStatus, WorkflowRunRow
from jobsboard.orchestrator.runner import cancel_runs_for_subject, start
from jobsboard.orchestrator.workflows import WorkflowKind

log = logging.getLogger(__name__)
Clock = Callable[[], datetime]


class ErasurePending(Exception):
    """S-9 D6: the application is being erased; uploads and stage changes are refused (409)."""

    def __init__(self, application_id: str) -> None:
        super().__init__(f"erasure pending: {application_id}")
        self.application_id = application_id


class ErasureRequestNotFound(Exception):
    def __init__(self, request_id: str) -> None:
        super().__init__(f"erasure request not found: {request_id}")
        self.request_id = request_id


def _hmac(text: str) -> str:
    return hmac.new(settings.erasure_hash_key(), text.encode("utf-8"), hashlib.sha256).hexdigest()


def subject_hash(application_id: str) -> str:
    """D2: lowercase hex HMAC-SHA256 of "application:" + id."""
    return _hmac("application:" + application_id)


def requester_hash(user_id: str) -> str:
    return _hmac("user:" + user_id)


@dataclass(frozen=True)
class RequestView:
    request_id: str
    status: str
    requested_at: datetime
    deadline_at: datetime
    completed_at: datetime | None

    def as_json(self) -> dict:
        def iso(t: datetime | None) -> str | None:
            return None if t is None else t.astimezone(UTC).isoformat()

        return {"request_id": self.request_id, "status": self.status, "requested_at": iso(self.requested_at),
                "deadline_at": iso(self.deadline_at), "completed_at": iso(self.completed_at)}


def _view(row: ErasureRequestRow) -> RequestView:
    return RequestView(row.id, row.status, row.requested_at, row.deadline_at, row.completed_at)


def _pending_for(s, application_id: str) -> ErasureRequestRow | None:
    return s.execute(select(ErasureRequestRow).where(
        ErasureRequestRow.application_id == application_id, ErasureRequestRow.status == "pending")).scalars().first()


def request_erasure(application_id: str, *, user_id: str | None, origin: str, now: Clock) -> RequestView:
    """S-9 §4: hide and freeze the application, record the request, start Sweeper, then cancel the
    documents' unfinished runs. A pending request is returned as it is (R6), after cancelling again.
    The caller has checked that the application exists, is not erased, and is the user's."""
    key = subject_hash(application_id)  # SettingsError before anything is stored
    who = requester_hash(user_id) if user_id is not None else None
    created = False
    try:
        with transaction() as s:
            app = s.execute(select(ApplicationRow).where(ApplicationRow.application_id == application_id)
                            .with_for_update()).scalar_one()  # two requests at once: one after the other
            row = _pending_for(s, application_id)
            if row is None:
                posting = s.get(PostingRow, app.posting_id)
                t = now()
                row = ErasureRequestRow(
                    id=uuid.uuid4().hex, origin=origin, subject_hash=key, requester_hash=who,
                    requester_id=user_id,  # S-5 D4: kept while pending, for erasure_done
                    application_id=application_id, jurisdiction=app.jurisdiction,
                    legal_entity=s.get(OfficeRow, posting.office_id).legal_entity, status="pending",
                    requested_at=t, deadline_at=t + timedelta(minutes=settings.ERASURE_MAX_MINUTES))
                s.add(row)
                app.erasure_requested_at = t
                s.flush()
                created = True
            view = _view(row)
            document_ids = [d.id for d in documents_of(s, application_id)]
    except IntegrityError:  # R6 backstop: another request won the partial unique index
        with transaction() as s:
            view = _view(_pending_for(s, application_id))
            document_ids = [d.id for d in documents_of(s, application_id)]
    if created:
        start(WorkflowKind.ERASURE.value, view.request_id, now=now)
        log.info("erasure requested: %s (%s)", view.request_id, origin)
    for document_id in document_ids:  # R3, AC-33
        cancel_runs_for_subject(document_id, now=now)
    return view


def request_for(request_id: str, user_id: str) -> RequestView:
    """GET /erasure-requests/{id}: only the requester (R5); retention requests have none."""
    with transaction() as s:
        row = s.get(ErasureRequestRow, request_id)
        if row is None or row.requester_hash is None or not hmac.compare_digest(
                row.requester_hash, requester_hash(user_id)):
            raise ErasureRequestNotFound(request_id)
        return _view(row)


# --- the worker's checks (D7, D8) ---------------------------------------------------------------


def check_retention(*, now: Clock) -> int:
    """D7: start erasure for every application whose retention date has passed. Returns how many."""
    today = now().astimezone(UTC).date()
    with transaction() as s:
        due = s.execute(select(ApplicationRow.application_id).where(
            ApplicationRow.retention_until < today, ApplicationRow.erasure_requested_at.is_(None))).scalars().all()
    for application_id in due:
        request_erasure(application_id, user_id=None, origin="retention", now=now)
    if due:
        log.info("retention: %d erasure requests started", len(due))
    return len(due)


def check_deadlines(*, now: Clock, mailer: Mailer | None) -> tuple[int, int]:
    """D8: for pending requests past their deadline, alert once, and start a new erasure run every
    ERASURE_RETRY_MINUTES while the latest one failed. Returns (alerts sent or logged, runs started)."""
    t = now()
    alerted, restarted = 0, 0
    with transaction() as s:
        late = s.execute(select(ErasureRequestRow).where(
            ErasureRequestRow.status == "pending", ErasureRequestRow.deadline_at < t)).scalars().all()
        to_alert = [r.id for r in late if r.alerted_at is None]
        for r in late:
            if r.alerted_at is None:
                r.alerted_at = t
        to_restart = []
        for r in late:
            latest = s.execute(select(WorkflowRunRow).where(WorkflowRunRow.subject_id == r.id)
                               .order_by(WorkflowRunRow.started_at.desc()).limit(1)).scalars().first()
            failed = latest is None or latest.status in (RunStatus.FAILED.value, RunStatus.REJECTED.value)
            old_enough = latest is None or t - latest.started_at >= timedelta(minutes=settings.ERASURE_RETRY_MINUTES)
            if failed and old_enough:
                to_restart.append(r.id)
    for request_id in to_alert:
        alerted += 1
        log.error("erasure request %s is past its deadline of %d minutes", request_id, settings.ERASURE_MAX_MINUTES)
        to = settings.mail_settings().alert_to
        if to and mailer is not None:
            try:
                mailer.send(to, "Jobs board: an erasure request is overdue",
                            f"Erasure request {request_id} was not completed within "
                            f"{settings.ERASURE_MAX_MINUTES} minutes. It is retried every "
                            f"{settings.ERASURE_RETRY_MINUTES} minutes until it succeeds.\n")
            except Exception:  # noqa: BLE001 - a failed email must not stop the retries
                log.exception("erasure alert for %s could not be emailed", request_id)
    for request_id in to_restart:
        start(WorkflowKind.ERASURE.value, request_id, now=now)
        restarted += 1
    return alerted, restarted
