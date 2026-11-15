"""S-7: apply with my employee account (docs/design/S-7.md §4, §6)."""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from jobsboard.db.models import ApplicationRow
from jobsboard.db.postings import PostingRow
from jobsboard.db.stores import SqlApplicationStore
from jobsboard.pipeline import Application
from jobsboard.postings import PostingNotFound

Clock = Callable[[], datetime]


class ApplyError(Exception):
    """Base class for S-7 errors (PostingNotFound comes from S-6 and is not one)."""


class AlreadyApplied(ApplyError):
    def __init__(self, posting_id: str, applicant_id: str, application_id: str) -> None:
        super().__init__(f"already applied to {posting_id}: {application_id}")
        self.posting_id = posting_id
        self.applicant_id = applicant_id
        self.application_id = application_id


class PostingNotOpen(ApplyError):
    def __init__(self, posting_id: str) -> None:
        super().__init__(f"posting is closed: {posting_id}")
        self.posting_id = posting_id


@dataclass(frozen=True)
class MyApplication:
    application_id: str
    posting_id: str
    posting_title: str
    applied_at: datetime


def _existing(session: Session, posting_id: str, applicant_id: str) -> str | None:
    return session.execute(
        select(ApplicationRow.application_id).where(
            ApplicationRow.posting_id == posting_id, ApplicationRow.applicant_id == applicant_id
        )
    ).scalar_one_or_none()


def apply(session: Session, posting_id: str, applicant_id: str, *, now: Clock) -> Application:
    """R1 to R4 and R6, checked in R7's order: posting exists, not already applied, open."""
    posting = session.get(PostingRow, posting_id)
    if posting is None:
        raise PostingNotFound(posting_id)
    earlier = _existing(session, posting_id, applicant_id)
    if earlier is not None:
        raise AlreadyApplied(posting_id, applicant_id, earlier)
    if posting.status != "open":
        raise PostingNotOpen(posting_id)
    try:
        with session.begin_nested():  # a savepoint, so a lost race leaves the session usable
            return SqlApplicationStore(session).create(posting_id, applicant_id, applied_at=now())
    except IntegrityError:
        # R6: another request for the same employee and posting committed first.
        winner = _existing(session, posting_id, applicant_id)
        if winner is None:
            raise
        raise AlreadyApplied(posting_id, applicant_id, winner) from None


def applied_at_of(session: Session, application_id: str) -> datetime:
    return session.execute(
        select(ApplicationRow.applied_at).where(ApplicationRow.application_id == application_id)
    ).scalar_one()


def applications_of(session: Session, applicant_id: str) -> list[MyApplication]:
    """R5: only this employee's applications; newest first, ties by id ascending (D5)."""
    rows = session.execute(
        select(ApplicationRow.application_id, ApplicationRow.posting_id, PostingRow.title,
               ApplicationRow.applied_at)
        .join(PostingRow, PostingRow.id == ApplicationRow.posting_id)
        .where(ApplicationRow.applicant_id == applicant_id)
        .order_by(ApplicationRow.applied_at.desc(), ApplicationRow.application_id.asc())
    ).all()
    return [MyApplication(*row) for row in rows]
