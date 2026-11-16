"""PostgreSQL-backed stores. Each store works inside one caller-owned transaction."""
from __future__ import annotations

import uuid
from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from jobsboard.auth.models import OfficeRow, UserRow
from jobsboard.compliance.jurisdiction import resolve
from jobsboard.db.models import ApplicationRow
from jobsboard.db.postings import PostingRow
from jobsboard.pipeline import Application, ApplicationNotFound, Stage


def application_exists(session: Session, application_id: str) -> bool:
    """Subject check for application workflows (Conductor R6). Does not lock the row."""
    return session.get(ApplicationRow, application_id) is not None


def _to_domain(row: ApplicationRow) -> Application:
    return Application(
        application_id=row.application_id,
        posting_id=row.posting_id,
        applicant_id=row.applicant_id,
        stage=Stage(row.stage),
    )


class SqlApplicationStore:
    """Same methods as the in-memory `ApplicationStore` (pipeline.ApplicationRepository)."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def create(
        self,
        posting_id: str,
        applicant_id: str,
        *,
        applied_at: datetime | None = None,
        frozen: dict[str, object] | None = None,
    ) -> Application:
        """Insert an application at Applied. `posting_id` and `applicant_id` must exist; S-7's
        checks (`jobsboard.applications.apply`) run before this. `frozen` holds S-17's apply-time
        columns; without it the jurisdiction is worked out from the two offices (S-17 R1)."""
        values = dict(frozen or {})
        values.setdefault("jurisdiction", self._jurisdiction(posting_id, applicant_id))
        row = ApplicationRow(
            application_id=uuid.uuid4().hex,
            posting_id=posting_id,
            applicant_id=applicant_id,
            stage=Stage.APPLIED.value,
            applied_at=applied_at or datetime.now(UTC),
            **values,
        )
        self._session.add(row)
        self._session.flush()
        return _to_domain(row)

    def _jurisdiction(self, posting_id: str, applicant_id: str) -> str:
        posting = self._session.get(PostingRow, posting_id)
        applicant = self._session.get(UserRow, applicant_id)
        posting_office = self._session.get(OfficeRow, posting.office_id) if posting else None
        applicant_office = self._session.get(OfficeRow, applicant.office_id) if applicant else None
        return resolve(applicant_office.country if applicant_office else None,
                       posting_office.country if posting_office else None).value

    def get(self, application_id: str) -> Application:
        # Locks the row until the transaction ends, so two concurrent moves of the same
        # application run one after the other and the second sees the first's stage.
        row = self._session.execute(
            select(ApplicationRow)
            .where(ApplicationRow.application_id == application_id)
            .with_for_update()
        ).scalar_one_or_none()
        if row is None:
            raise ApplicationNotFound(application_id)
        return _to_domain(row)

    def list_for_posting(self, posting_id: str) -> list[Application]:
        rows = self._session.execute(
            select(ApplicationRow)
            .where(ApplicationRow.posting_id == posting_id, ApplicationRow.erasure_requested_at.is_(None))  # S-9 D6
            .order_by(ApplicationRow.seq)
        ).scalars()
        return [_to_domain(r) for r in rows]

    def save(self, app: Application) -> None:
        row = self._session.get(ApplicationRow, app.application_id)
        if row is None:
            raise ApplicationNotFound(app.application_id)
        moved_from = row.stage
        row.posting_id = app.posting_id
        row.applicant_id = app.applicant_id
        row.stage = app.stage.value
        if moved_from != row.stage:  # S-13 §5, AG-8 §4: a move, in the move's transaction
            self._stage_changed(row, moved_from)
        self._session.flush()

    def _stage_changed(self, row: ApplicationRow, moved_from: str) -> None:
        from jobsboard import settings
        from jobsboard.notifications import emit

        posting = self._session.get(PostingRow, row.posting_id)
        data = {"title": posting.title, "stage": row.stage, "label": settings.APPLICANT_STAGE_LABELS[row.stage]}
        if row.stage == Stage.REJECTED.value:
            row.stage_before_rejection = moved_from
            recruiter = self._session.get(UserRow, posting.created_by)
            data |= {"last_label": settings.APPLICANT_STAGE_LABELS[moved_from],
                     "contact_name": recruiter.display_name, "contact_email": recruiter.email}
        self._session.flush()
        emit(self._session, "stage_changed", application_id=row.application_id, data=data)
