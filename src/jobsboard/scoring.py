"""S-4 fit score and skill finding (docs/design/S-4.md §4, §6). Domain only, no I/O."""
from __future__ import annotations

import re
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from fractions import Fraction
from math import floor

SCORER_VERSION = "s4-v1"


class InvalidSkill(ValueError):
    def __init__(self, skill: str) -> None:
        super().__init__(f"invalid skill: {skill!r}")
        self.skill = skill


@dataclass(frozen=True)
class Score:
    fit_score: int
    matched_required: tuple[str, ...]
    missing_required: tuple[str, ...]
    matched_preferred: tuple[str, ...]
    missing_preferred: tuple[str, ...]
    meets_minimum: bool


def _key(skill: str) -> str:
    return skill.strip().casefold()


def _check(skills: Sequence[str]) -> None:
    for skill in skills:
        if not skill.strip():
            raise InvalidSkill(skill)


def _dedupe(skills: Sequence[str], exclude: frozenset[str] = frozenset()) -> tuple[str, ...]:
    """R4: first position and stripped spelling; skip keys in `exclude`."""
    seen = set(exclude)
    kept: list[str] = []
    for skill in skills:
        key = _key(skill)
        if key in seen:
            continue
        seen.add(key)
        kept.append(skill.strip())
    return tuple(kept)


def score(
    required: Sequence[str],
    preferred: Sequence[str],
    found: Iterable[str],
    *,
    w_req: Fraction,
    w_pref: Fraction,
) -> Score:
    """R1 to R5. Raises InvalidSkill (first empty posting skill, required then preferred),
    ValueError (weights do not sum to 1) or TypeError (`found` is a single string)."""
    if isinstance(found, str):
        raise TypeError("found must be an iterable of skills, not a single string")
    _check(required)
    _check(preferred)
    if Fraction(w_req) + Fraction(w_pref) != 1:
        raise ValueError(f"weights must sum to 1, not {w_req + w_pref}")

    req = _dedupe(required)
    pref = _dedupe(preferred, exclude=frozenset(_key(s) for s in req))  # also required: counts as required only
    have = {_key(s) for s in found if s.strip()}

    matched_req = tuple(s for s in req if _key(s) in have)
    missing_req = tuple(s for s in req if _key(s) not in have)
    matched_pref = tuple(s for s in pref if _key(s) in have)
    missing_pref = tuple(s for s in pref if _key(s) not in have)

    req_part = Fraction(len(matched_req), len(req)) if req else Fraction(1)
    pref_part = Fraction(len(matched_pref), len(pref)) if pref else Fraction(1)
    fit = floor(100 * (Fraction(w_req) * req_part + Fraction(w_pref) * pref_part) + Fraction(1, 2))

    return Score(fit, matched_req, missing_req, matched_pref, missing_pref, not missing_req)


def _is_word_char(ch: str) -> bool:
    return ch.isalnum() or ch == "_"


def _occurs(text: str, skill: str) -> bool:
    """R6 on already case-folded text and skill."""
    pattern = r"\s+".join(re.escape(part) for part in skill.split())
    for m in re.finditer(pattern, text):
        before = text[m.start() - 1] if m.start() > 0 else None
        after = text[m.end()] if m.end() < len(text) else None
        if (before is None or not _is_word_char(before)) and (after is None or not _is_word_char(after)):
            return True
    return False


def find_skills(text: str, posting_skills: Sequence[str]) -> frozenset[str]:
    """R6: the posting skills (stripped spelling) found in `text` as whole words, ignoring case.
    Raises InvalidSkill for a posting skill that is empty after strip()."""
    _check(posting_skills)
    folded = text.casefold()
    return frozenset(s.strip() for s in posting_skills if _occurs(folded, s.strip().casefold()))
