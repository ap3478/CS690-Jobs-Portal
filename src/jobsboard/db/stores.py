"""PostgreSQL-backed stores. Each store works inside one caller-owned transaction."""
from __future__ import annotations

import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from jobsboard.db.models import ApplicationRow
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

    def create(self, posting_id: str, applicant_id: str) -> Application:
        row = ApplicationRow(
            application_id=uuid.uuid4().hex,
            posting_id=posting_id,
            applicant_id=applicant_id,
            stage=Stage.APPLIED.value,
        )
        self._session.add(row)
        self._session.flush()
        return _to_domain(row)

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
            .where(ApplicationRow.posting_id == posting_id)
            .order_by(ApplicationRow.seq)
        ).scalars()
        return [_to_domain(r) for r in rows]

    def save(self, app: Application) -> None:
        row = self._session.get(ApplicationRow, app.application_id)
        if row is None:
            raise ApplicationNotFound(app.application_id)
        row.posting_id = app.posting_id
        row.applicant_id = app.applicant_id
        row.stage = app.stage.value
        self._session.flush()
