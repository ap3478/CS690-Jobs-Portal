"""S-6 postings in PostgreSQL: tables (migration 0004) and the store (S-6 §4, §5, R6, R7)."""
from __future__ import annotations

import uuid
from collections.abc import Callable
from datetime import UTC, datetime
from typing import Any

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    select,
    update,
)
from sqlalchemy.orm import Mapped, Session, mapped_column

from jobsboard.auth.models import OfficeRow
from jobsboard.db.models import Base
from jobsboard.postings import OfficeNotFound, PostingDraft, PostingNotFound, skill_key

Clock = Callable[[], datetime]


class PostingRow(Base):
    __tablename__ = "postings"
    __table_args__ = (CheckConstraint("status IN ('open', 'closed')", name="ck_postings_status"),)

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    title: Mapped[str] = mapped_column(Text, nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    level: Mapped[str] = mapped_column(Text, nullable=False)
    location: Mapped[str] = mapped_column(Text, nullable=False)
    office_id: Mapped[str] = mapped_column(ForeignKey("offices.id"), nullable=False)
    status: Mapped[str] = mapped_column(String(8), nullable=False)
    created_by: Mapped[str] = mapped_column(ForeignKey("users.id"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    closed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class PostingSkillRow(Base):
    __tablename__ = "posting_skills"
    __table_args__ = (
        UniqueConstraint("posting_id", "normalized"),
        CheckConstraint("kind IN ('required', 'preferred')", name="ck_posting_skills_kind"),
    )

    posting_id: Mapped[str] = mapped_column(
        ForeignKey("postings.id", ondelete="CASCADE"), primary_key=True
    )
    kind: Mapped[str] = mapped_column(String(9), primary_key=True)
    position: Mapped[int] = mapped_column(Integer, primary_key=True)
    skill: Mapped[str] = mapped_column(Text, nullable=False)
    normalized: Mapped[str] = mapped_column(Text, nullable=False)


def _iso(t: datetime | None) -> str | None:
    return t.astimezone(UTC).isoformat() if t is not None else None


def _view(s: Session, row: PostingRow) -> dict[str, Any]:
    office = s.get(OfficeRow, row.office_id)
    skills = s.execute(
        select(PostingSkillRow)
        .where(PostingSkillRow.posting_id == row.id)
        .order_by(PostingSkillRow.kind, PostingSkillRow.position)
    ).scalars().all()
    return {
        "posting_id": row.id,
        "title": row.title,
        "description": row.description,
        "level": row.level,
        "location": row.location,
        "office_id": row.office_id,
        "office_name": office.name if office else None,
        "required_skills": [k.skill for k in skills if k.kind == "required"],
        "preferred_skills": [k.skill for k in skills if k.kind == "preferred"],
        "status": row.status,
        "created_at": _iso(row.created_at),
        "closed_at": _iso(row.closed_at),
    }


def create_posting(s: Session, draft: PostingDraft, created_by: str, *, now: Clock) -> dict[str, Any]:
    """Write the posting and its skills in the caller's transaction (R6)."""
    if s.get(OfficeRow, draft.office_id) is None:
        raise OfficeNotFound(draft.office_id)
    row = PostingRow(
        id=uuid.uuid4().hex,
        title=draft.title,
        description=draft.description,
        level=draft.level,
        location=draft.location,
        office_id=draft.office_id,
        status="open",
        created_by=created_by,
        created_at=now(),
    )
    s.add(row)
    s.flush()
    for kind, skills in (("required", draft.required_skills), ("preferred", draft.preferred_skills)):
        for position, skill in enumerate(skills):
            s.add(PostingSkillRow(posting_id=row.id, kind=kind, position=position,
                                  skill=skill, normalized=skill_key(skill)))
    s.flush()
    return _view(s, row)


def get_posting(s: Session, posting_id: str) -> dict[str, Any]:
    row = s.get(PostingRow, posting_id)
    if row is None:
        raise PostingNotFound(posting_id)
    return _view(s, row)


def list_open(s: Session) -> list[dict[str, Any]]:
    """The board (R4): open postings, newest first, ties by posting_id ascending (D5)."""
    rows = s.execute(
        select(PostingRow, OfficeRow.name)
        .join(OfficeRow, OfficeRow.id == PostingRow.office_id)
        .where(PostingRow.status == "open")
        .order_by(PostingRow.created_at.desc(), PostingRow.id.asc())
    ).all()
    return [
        {
            "posting_id": p.id,
            "title": p.title,
            "level": p.level,
            "location": p.location,
            "office_id": p.office_id,
            "office_name": office_name,
            "created_at": _iso(p.created_at),
        }
        for p, office_name in rows
    ]


def close_posting(s: Session, posting_id: str, *, now: Clock) -> dict[str, Any]:
    """R7: one conditional update, so the first close's time is kept. The first close also sets
    each application's retention date (AG-4 R7, §5)."""
    closed = s.execute(
        update(PostingRow)
        .where(PostingRow.id == posting_id, PostingRow.status == "open")
        .values(status="closed", closed_at=now())
    ).rowcount
    s.expire_all()
    if closed:
        from jobsboard.agents.compliance import retention_until
        from jobsboard.compliance.jurisdiction import Jurisdiction
        from jobsboard.db.models import ApplicationRow

        closed_at = s.get(PostingRow, posting_id).closed_at
        for application in s.execute(select(ApplicationRow).where(ApplicationRow.posting_id == posting_id)).scalars():
            application.retention_until = retention_until(closed_at, Jurisdiction(application.jurisdiction))
        s.flush()
    return get_posting(s, posting_id)
