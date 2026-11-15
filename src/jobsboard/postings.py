"""S-6 postings: validation rules (docs/design/S-6.md §4 to §8). Domain only, no I/O."""
from __future__ import annotations

import unicodedata
from collections.abc import Sequence
from dataclasses import dataclass

# §5: maximum lengths after strip(), inclusive, counted with len() (Unicode code points).
MAX_LENGTH = {"title": 200, "description": 10_000, "level": 50, "location": 100}
MAX_SKILLS = 30
MAX_SKILL_LENGTH = 50
_LINE_BREAKS = frozenset("\n\r")


class PostingError(Exception):
    """Base class for S-6 domain errors."""


class InvalidPosting(PostingError):
    def __init__(self, field: str, reason: str) -> None:
        super().__init__(f"invalid {field}: {reason}")
        self.field = field
        self.reason = reason


class PostingNotFound(PostingError):
    def __init__(self, posting_id: str) -> None:
        super().__init__(f"posting not found: {posting_id}")
        self.posting_id = posting_id


class OfficeNotFound(PostingError):
    def __init__(self, office_id: str) -> None:
        super().__init__(f"office not found: {office_id}")
        self.office_id = office_id


@dataclass(frozen=True)
class PostingDraft:
    """A validated posting: stripped values, skills de-duplicated (R2), no overlap (R3)."""

    title: str
    description: str
    level: str
    location: str
    office_id: str
    required_skills: tuple[str, ...]
    preferred_skills: tuple[str, ...]


def _has_control(value: str, *, allow_line_breaks: bool) -> bool:
    for ch in value:
        if allow_line_breaks and ch in _LINE_BREAKS:
            continue
        if unicodedata.category(ch) == "Cc":
            return True
    return False


def _text(field: str, value: str, *, allow_line_breaks: bool = False) -> str:
    stripped = value.strip()
    if not stripped:
        raise InvalidPosting(field, "empty")
    if len(stripped) > MAX_LENGTH[field]:
        raise InvalidPosting(field, f"too long (max {MAX_LENGTH[field]})")
    if _has_control(stripped, allow_line_breaks=allow_line_breaks):
        raise InvalidPosting(field, "control characters")
    return stripped


def _skill_list(field: str, skills: Sequence[str]) -> tuple[str, ...]:
    if len(skills) > MAX_SKILLS:  # counted as sent, before removing repeats (§5)
        raise InvalidPosting(field, f"too many (max {MAX_SKILLS})")
    for k, skill in enumerate(skills):
        stripped = skill.strip()
        if not stripped:
            raise InvalidPosting(field, f"item {k}: empty")
        if len(stripped) > MAX_SKILL_LENGTH:
            raise InvalidPosting(field, f"item {k}: too long (max {MAX_SKILL_LENGTH})")
        if _has_control(stripped, allow_line_breaks=False):
            raise InvalidPosting(field, f"item {k}: control characters")
    return normalize_skills(skills)


def skill_key(skill: str) -> str:
    """R2: skills are the same when equal after strip() and casefold()."""
    return skill.strip().casefold()


def normalize_skills(skills: Sequence[str]) -> tuple[str, ...]:
    """Strip each skill and keep only the first of any repeats (R2), with its spelling."""
    seen: set[str] = set()
    kept: list[str] = []
    for skill in skills:
        key = skill_key(skill)
        if key in seen:
            continue
        seen.add(key)
        kept.append(skill.strip())
    return tuple(kept)


def make_draft(
    title: str,
    description: str,
    level: str,
    location: str,
    office_id: str,
    required_skills: Sequence[str],
    preferred_skills: Sequence[str],
) -> PostingDraft:
    """Check §5 in the order of D6 and raise the first problem as InvalidPosting. Whether the
    office exists is checked afterwards by the store (404, D6)."""
    title_ = _text("title", title)
    description_ = _text("description", description, allow_line_breaks=True)
    level_ = _text("level", level)
    location_ = _text("location", location)
    required = _skill_list("required_skills", required_skills)
    preferred = _skill_list("preferred_skills", preferred_skills)
    required_keys = {skill_key(s) for s in required}
    for skill in preferred:  # R3: the first preferred skill that is also required
        if skill_key(skill) in required_keys:
            raise InvalidPosting("preferred_skills", f"also required: {skill}")
    return PostingDraft(title_, description_, level_, location_, office_id.strip(), required, preferred)
