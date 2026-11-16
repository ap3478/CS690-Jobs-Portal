"""S-8 documents in PostgreSQL (migration 0007). The portal creates a row; each agent writes only
its own columns (S-8 §5): Porter the intake columns, Sentinel the scan columns, Scribe the
extraction columns, Warden `redacted_text` and `compliance_findings` (AG-4 §5)."""
from __future__ import annotations

from datetime import datetime

from sqlalchemy import BigInteger, DateTime, ForeignKey, Identity, Integer, String, Text, delete, func, select
from sqlalchemy.orm import Mapped, Session, mapped_column

import jobsboard.db.models  # noqa: F401  (the applications table that documents point at)
from jobsboard.db.models import Base


class DocumentRow(Base):
    __tablename__ = "documents"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    application_id: Mapped[str] = mapped_column(
        String(32), ForeignKey("applications.application_id", ondelete="CASCADE"), index=True, nullable=False
    )
    filename: Mapped[str] = mapped_column(Text, nullable=False)
    declared_content_type: Mapped[str | None] = mapped_column(Text)
    upload_key: Mapped[str] = mapped_column(Text, nullable=False)
    uploaded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    size: Mapped[int] = mapped_column(BigInteger, nullable=False)
    sha256: Mapped[str] = mapped_column(String(64), nullable=False)
    detected_type: Mapped[str | None] = mapped_column(String(8))
    storage_key: Mapped[str | None] = mapped_column(Text)
    scan_status: Mapped[str] = mapped_column(String(12), nullable=False)
    refused_reason: Mapped[str | None] = mapped_column(String(20))
    scan_signature: Mapped[str | None] = mapped_column(Text)
    scan_engine_version: Mapped[str | None] = mapped_column(Text)
    scanned_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    extracted_text: Mapped[str | None] = mapped_column(Text)
    extraction_method: Mapped[str | None] = mapped_column(String(8))
    pages: Mapped[int | None] = mapped_column(Integer)
    extracted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    redacted_text: Mapped[str | None] = mapped_column(Text)


class ComplianceFindingRow(Base):
    """AG-4 §5: kind and action only; never the matched value, never a position."""

    __tablename__ = "compliance_findings"

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    document_id: Mapped[str] = mapped_column(
        String(32), ForeignKey("documents.id", ondelete="CASCADE"), index=True, nullable=False
    )
    kind: Mapped[str] = mapped_column(String(40), nullable=False)
    action: Mapped[str] = mapped_column(String(12), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)


# --- portal ---------------------------------------------------------------------------------


def create_document(
    s: Session,
    *,
    document_id: str,
    application_id: str,
    filename: str,
    declared_content_type: str | None,
    upload_key: str,
    size: int,
    sha256: str,
    uploaded_at: datetime,
) -> DocumentRow:
    row = DocumentRow(
        id=document_id, application_id=application_id, filename=filename,
        declared_content_type=declared_content_type, upload_key=upload_key, size=size, sha256=sha256,
        uploaded_at=uploaded_at, scan_status="received",
    )
    s.add(row)
    s.flush()
    return row


def get_document(s: Session, document_id: str) -> DocumentRow | None:
    return s.get(DocumentRow, document_id)


def document_exists(s: Session, document_id: str) -> bool:
    """Subject check for the document workflow (Conductor R6)."""
    return s.get(DocumentRow, document_id) is not None


def documents_of(s: Session, application_id: str) -> list[DocumentRow]:
    return list(s.execute(
        select(DocumentRow).where(DocumentRow.application_id == application_id)
        .order_by(DocumentRow.uploaded_at, DocumentRow.id)
    ).scalars())


def count_for_application(s: Session, application_id: str) -> int:
    return s.execute(
        select(func.count()).select_from(DocumentRow).where(DocumentRow.application_id == application_id)
    ).scalar_one()


# --- agents (each writes only its own columns) ------------------------------------------------


def _row(s: Session, document_id: str) -> DocumentRow:
    row = s.get(DocumentRow, document_id, with_for_update=True)
    if row is None:
        raise LookupError(f"document not found: {document_id}")
    return row


def mark_quarantined(s: Session, document_id: str, *, detected_type: str, storage_key: str) -> None:
    """Porter (AG-1 R4)."""
    row = _row(s, document_id)
    row.detected_type, row.storage_key, row.scan_status = detected_type, storage_key, "quarantined"


def mark_refused(
    s: Session,
    document_id: str,
    *,
    reason: str,
    now: datetime,
    detected_type: str | None = None,
    signature: str | None = None,
    engine_version: str | None = None,
) -> None:
    """Porter (AG-1 R2) or Sentinel (AG-2 R6): the bytes are already deleted. The first time a
    document is refused, the applicant is told (AG-8 §4, `file_refused`)."""
    row = _row(s, document_id)
    if row.scan_status != "refused":
        from jobsboard.db.models import ApplicationRow
        from jobsboard.db.postings import PostingRow
        from jobsboard.notifications import emit

        posting = s.get(PostingRow, s.get(ApplicationRow, row.application_id).posting_id)
        emit(s, "file_refused", application_id=row.application_id,
             data={"title": posting.title, "filename": row.filename, "reason": reason})
    row.scan_status, row.refused_reason, row.storage_key, row.scanned_at = "refused", reason, None, now
    if detected_type is not None:
        row.detected_type = detected_type
    if signature is not None:
        row.scan_signature = signature
    if engine_version is not None:
        row.scan_engine_version = engine_version


def mark_clean(s: Session, document_id: str, *, storage_key: str, engine_version: str, now: datetime) -> None:
    """Sentinel (AG-2 R7)."""
    row = _row(s, document_id)
    row.scan_status, row.storage_key, row.scan_engine_version, row.scanned_at = (
        "clean", storage_key, engine_version, now)


def save_compliance(s: Session, document_id: str, *, redacted_text: str, findings: list[tuple[str, str]]) -> None:
    """Warden (AG-4 §5): the redacted text, and the findings replacing any earlier ones."""
    row = _row(s, document_id)
    row.redacted_text = redacted_text
    s.execute(delete(ComplianceFindingRow).where(ComplianceFindingRow.document_id == document_id))
    s.add_all(ComplianceFindingRow(document_id=document_id, kind=k, action=a) for k, a in findings)
    s.flush()


def compliance_findings(s: Session, document_id: str) -> list[tuple[str, str]]:
    rows = s.execute(select(ComplianceFindingRow.kind, ComplianceFindingRow.action)
                     .where(ComplianceFindingRow.document_id == document_id)
                     .order_by(ComplianceFindingRow.id)).all()
    return [(k, a) for k, a in rows]


def save_extraction(s: Session, document_id: str, *, text: str, method: str, pages: int, now: datetime) -> None:
    """Scribe (AG-3 §5)."""
    row = _row(s, document_id)
    row.extracted_text, row.extraction_method, row.pages, row.extracted_at = text, method, pages, now
