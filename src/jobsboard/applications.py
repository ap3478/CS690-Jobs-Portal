"""S-7: apply with my employee account (docs/design/S-7.md §4, §6)."""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from jobsboard import settings
from jobsboard.auth.models import OfficeRow, UserRow
from jobsboard.compliance.jurisdiction import resolve
from jobsboard.compliance.notice import PROFILE_VERSION, Notice, llm_allowed_for, notice_for
from jobsboard.db.models import ApplicationRow
from jobsboard.db.postings import PostingRow
from jobsboard.db.stores import SqlApplicationStore
from jobsboard.pipeline import Application, Stage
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


class NoticeNotAcknowledged(ApplyError):
    """S-17 R3: no acknowledgement of the current privacy notice. Carries that notice."""

    def __init__(self, posting_id: str, notice: Notice) -> None:
        super().__init__(f"privacy notice not acknowledged for posting {posting_id}")
        self.posting_id = posting_id
        self.notice = notice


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
    stage: str
    stage_before_rejection: str | None
    contact_name: str
    contact_email: str

    def as_json(self) -> dict:
        """S-2 §4, S-13 §4: the applicant's label; the stage reached and the contact once rejected."""
        from datetime import UTC

        from jobsboard import settings

        labels = settings.APPLICANT_STAGE_LABELS
        rejected = self.stage == Stage.REJECTED.value
        return {
            "application_id": self.application_id, "posting_id": self.posting_id,
            "posting_title": self.posting_title, "applied_at": self.applied_at.astimezone(UTC).isoformat(),
            "status": labels[self.stage],
            "last_stage_reached": labels[self.stage_before_rejection]
            if rejected and self.stage_before_rejection else None,
            "feedback_contact": {"display_name": self.contact_name, "email": self.contact_email} if rejected else None,
        }


def _existing(session: Session, posting_id: str, applicant_id: str) -> str | None:
    return session.execute(
        select(ApplicationRow.application_id).where(
            ApplicationRow.posting_id == posting_id, ApplicationRow.applicant_id == applicant_id
        )
    ).scalar_one_or_none()


def current_notice(session: Session, posting: PostingRow, applicant_id: str) -> Notice:
    """The privacy notice this applicant must acknowledge for this posting (S-17 §4)."""
    posting_office = session.get(OfficeRow, posting.office_id)
    applicant = session.get(UserRow, applicant_id)
    applicant_office = session.get(OfficeRow, applicant.office_id)
    jurisdiction = resolve(applicant_office.country, posting_office.country)
    return notice_for(posting_office, applicant_office, llm_allowed=llm_allowed_for(jurisdiction),
                      retention_days=settings.RETENTION_DAYS[jurisdiction.value],
                      contact_email=settings.privacy_contact_email())


def apply(
    session: Session,
    posting_id: str,
    applicant_id: str,
    *,
    now: Clock,
    notice_acknowledged: bool,
    notice_version: str | None,
) -> Application:
    """S-7 R1 to R4 and R6, in S-7 R7 / S-17 §4 order: posting exists, current notice acknowledged,
    not already applied, open. Freezes S-17's apply-time columns (S-17 R2)."""
    posting = session.get(PostingRow, posting_id)
    if posting is None:
        raise PostingNotFound(posting_id)
    notice = current_notice(session, posting, applicant_id)
    if notice_acknowledged is not True or notice_version != notice.notice_version:
        raise NoticeNotAcknowledged(posting_id, notice)
    earlier = _existing(session, posting_id, applicant_id)
    if earlier is not None:
        raise AlreadyApplied(posting_id, applicant_id, earlier)
    if posting.status != "open":
        raise PostingNotOpen(posting_id)
    t = now()
    frozen = {"jurisdiction": notice.jurisdiction.value, "compliance_profile_version": PROFILE_VERSION,
              "notice_version": notice.notice_version, "notice_ack_at": t, "lawful_basis": "legitimate_interests"}
    try:
        with session.begin_nested():  # a savepoint, so a lost race leaves the session usable
            application = SqlApplicationStore(session).create(posting_id, applicant_id, applied_at=t, frozen=frozen)
        # S-5 / AG-8 §4: two events, their notification runs queued in this same transaction.
        from jobsboard.notifications import emit

        emit(session, "applied", application_id=application.application_id, data={"title": posting.title})
        emit(session, "new_application", application_id=application.application_id, data={"title": posting.title})
        return application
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
               ApplicationRow.applied_at, ApplicationRow.stage, ApplicationRow.stage_before_rejection,
               UserRow.display_name, UserRow.email)
        .join(PostingRow, PostingRow.id == ApplicationRow.posting_id)
        .join(UserRow, UserRow.id == PostingRow.created_by)  # S-13 D1: the posting's recruiter
        .where(ApplicationRow.applicant_id == applicant_id, ApplicationRow.erasure_requested_at.is_(None))  # S-9 D6
        .order_by(ApplicationRow.applied_at.desc(), ApplicationRow.application_id.asc())
    ).all()
    return [MyApplication(*row) for row in rows]
