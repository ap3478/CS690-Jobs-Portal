"""Scout's tables (docs/design/AG-5.md §5): which posting skills an application's current resume
shows, and which document they came from. No resume text is stored here."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Integer, String, Text, delete, select
from sqlalchemy.orm import Mapped, Session, mapped_column

import jobsboard.db.documents  # noqa: F401  (the documents table these rows point at)
from jobsboard.db.models import Base


class ApplicationSkillRow(Base):
    __tablename__ = "application_skills"
    __table_args__ = (CheckConstraint("source IN ('rules', 'llm')", name="ck_application_skills_source"),)

    application_id: Mapped[str] = mapped_column(
        String(32), ForeignKey("applications.application_id", ondelete="CASCADE"), primary_key=True)
    normalized: Mapped[str] = mapped_column(Text, primary_key=True)
    document_id: Mapped[str] = mapped_column(
        String(32), ForeignKey("documents.id", ondelete="CASCADE"), index=True, nullable=False)
    skill: Mapped[str] = mapped_column(Text, nullable=False)
    source: Mapped[str] = mapped_column(String(8), nullable=False)
    prompt_version: Mapped[str | None] = mapped_column(Text)
    extracted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class SkillExtractionRow(Base):
    __tablename__ = "skill_extractions"
    __table_args__ = (CheckConstraint("source IN ('rules', 'llm')", name="ck_skill_extractions_source"),)

    application_id: Mapped[str] = mapped_column(
        String(32), ForeignKey("applications.application_id", ondelete="CASCADE"), primary_key=True)
    document_id: Mapped[str] = mapped_column(
        String(32), ForeignKey("documents.id", ondelete="CASCADE"), index=True, nullable=False)
    source: Mapped[str] = mapped_column(String(8), nullable=False)
    prompt_version: Mapped[str | None] = mapped_column(Text)
    skill_count: Mapped[int] = mapped_column(Integer, nullable=False)
    extracted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


@dataclass(frozen=True)
class StoredExtraction:
    source: str
    prompt_version: str | None
    skills: dict[str, str]  # normalized -> the posting's spelling


def stored_extraction(s: Session, application_id: str, document_id: str) -> StoredExtraction | None:
    """R7: the stored result if it came from this document."""
    head = s.get(SkillExtractionRow, application_id)
    if head is None or head.document_id != document_id:
        return None
    rows = s.execute(select(ApplicationSkillRow).where(ApplicationSkillRow.application_id == application_id)).scalars()
    return StoredExtraction(head.source, head.prompt_version, {r.normalized: r.skill for r in rows})


def replace_skills(
    s: Session,
    application_id: str,
    document_id: str,
    *,
    skills: list[tuple[str, str]],
    source: str,
    prompt_version: str | None,
    now: datetime,
) -> None:
    """R7: replace the application's rows and its extraction record in one transaction.
    `skills` holds (posting spelling, normalized) pairs."""
    s.execute(delete(ApplicationSkillRow).where(ApplicationSkillRow.application_id == application_id))
    s.add_all(ApplicationSkillRow(application_id=application_id, normalized=n, document_id=document_id, skill=name,
                                  source=source, prompt_version=prompt_version, extracted_at=now)
              for name, n in skills)
    head = s.get(SkillExtractionRow, application_id)
    if head is None:
        head = SkillExtractionRow(application_id=application_id)
        s.add(head)
    head.document_id, head.source, head.prompt_version = document_id, source, prompt_version
    head.skill_count, head.extracted_at = len(skills), now
    s.flush()
