"""S-3 ranked applicants with a minimum flag (docs/design/S-3.md §4 to §6). Domain only, no I/O."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from jobsboard.scoring import InvalidSkill

FLAG = "Does not meet minimum"

__all__ = ["FLAG", "Candidate", "DuplicateApplication", "InvalidFitScore", "InvalidSkill", "RankedEntry",
           "rank_applicants"]


class InvalidFitScore(ValueError):
    def __init__(self, application_id: str, fit_score: object) -> None:
        super().__init__(f"invalid fit score for {application_id}: {fit_score!r}")
        self.application_id = application_id
        self.fit_score = fit_score


class DuplicateApplication(ValueError):
    def __init__(self, application_id: str) -> None:
        super().__init__(f"duplicate application: {application_id}")
        self.application_id = application_id


@dataclass(frozen=True)
class Candidate:
    application_id: str
    skills: frozenset[str]
    fit_score: int
    applied_at: datetime | None = None  # D5: the tie order; None sorts after any time


@dataclass(frozen=True)
class RankedEntry:
    application_id: str
    fit_score: int
    meets_minimum: bool
    flag: str | None
    missing_required: tuple[str, ...]


def _key(skill: str) -> str:
    return skill.strip().casefold()


def _validate(required_skills: frozenset[str], candidates: list[Candidate]) -> None:
    """D3: everything is checked before ranking; the first problem in list order is raised."""
    for skill in required_skills:
        if not skill.strip():
            raise InvalidSkill(skill)
    seen: set[str] = set()
    for c in candidates:
        if isinstance(c.fit_score, bool) or not isinstance(c.fit_score, int) or not 0 <= c.fit_score <= 100:
            raise InvalidFitScore(c.application_id, c.fit_score)
        if c.application_id in seen:
            raise DuplicateApplication(c.application_id)
        seen.add(c.application_id)
        for skill in c.skills:
            if not skill.strip():
                raise InvalidSkill(skill)


def _missing(required: dict[str, str], skills: frozenset[str]) -> tuple[str, ...]:
    have = {_key(s) for s in skills}
    return tuple(sorted((spelling for k, spelling in required.items() if k not in have), key=str.casefold))


def rank_applicants(required_skills: frozenset[str], candidates: list[Candidate]) -> list[RankedEntry]:
    """R1 to R6. Meets-minimum first (R3), then fit score from highest (R4), then earliest
    `applied_at`, then application id (D5, A-18). The input is not changed (R6)."""
    _validate(required_skills, candidates)
    required: dict[str, str] = {}  # D1: equal after normalizing counts as one requirement
    for skill in sorted(required_skills):
        required.setdefault(_key(skill), skill.strip())

    entries = []
    for c in candidates:
        missing = _missing(required, c.skills)
        meets = not missing
        entries.append((c, RankedEntry(c.application_id, c.fit_score, meets, None if meets else FLAG, missing)))

    def order(item: tuple[Candidate, RankedEntry]) -> tuple[object, ...]:
        c, e = item
        return (not e.meets_minimum, -e.fit_score, c.applied_at is None,
                c.applied_at or datetime.min, c.application_id)

    return [e for _, e in sorted(entries, key=order)]
