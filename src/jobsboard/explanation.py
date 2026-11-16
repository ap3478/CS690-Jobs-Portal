"""S-12 fit explanations (docs/design/AG-7.md R2, R3). Pure functions: no I/O. Only the four skill
lists are used; no resume text or name ever reaches the template or the LLM (R1)."""
from __future__ import annotations

import json
from collections.abc import Sequence

from jobsboard.scoring import find_skills

SYSTEM_PROMPT = (
    "You write a short, neutral note for a recruiter explaining how a candidate's skills fit a job "
    "posting. Use plain English sentences, no headings or lists. Mention only the skills you are given."
)
PROMPT_TEMPLATE = (
    "Matched required skills: {mr}\nMissing required skills: {xr}\n"
    "Matched preferred skills: {mp}\nMissing preferred skills: {xp}\n"
    "Write at most {max_words} words. Name every required skill if there are four or fewer."
)


def _part(skills: Sequence[str], shown: int) -> str:
    text = ", ".join(skills[:shown])
    return text + (f" and {len(skills) - shown} more" if shown < len(skills) else "")


def _sentence(kind: str, matched: Sequence[str], missing: Sequence[str], shown_m: int, shown_x: int) -> str:
    total = len(matched) + len(missing)
    text = f"Matches {len(matched)} of {total} {kind} skills"
    if matched:
        text += f": {_part(matched, shown_m)}"
    if missing:
        text += f"; missing {_part(missing, shown_x)}"
    return text + "."


def _render(lists: list[Sequence[str]], shown: list[int], *, with_preferred: bool = True) -> str:
    mr, xr, mp, xp = lists
    parts = [_sentence("required", mr, xr, shown[0], shown[1]) if mr or xr else "No required skills."]
    if with_preferred and (mp or xp):
        parts.append(_sentence("preferred", mp, xp, shown[2], shown[3]))
    return " ".join(parts)


def _words(text: str) -> int:
    return len(text.split())


def template(
    matched_required: Sequence[str],
    missing_required: Sequence[str],
    matched_preferred: Sequence[str],
    missing_preferred: Sequence[str],
    *,
    max_words: int,
) -> str:
    """R2. Deterministic: the same lists always give the same text, never over `max_words`."""
    if max_words < 1:
        raise ValueError("max_words must be at least 1")
    lists = [list(matched_required), list(missing_required), list(matched_preferred), list(missing_preferred)]
    shown = [len(x) for x in lists]
    text = _render(lists, shown)
    while _words(text) > max_words:
        longer = [i for i in range(4) if shown[i] > 1]
        if not longer:
            break
        i = max(longer, key=lambda k: (shown[k], -k))  # most shown; ties in list order
        shown[i] -= 1
        text = _render(lists, shown)
    if _words(text) > max_words:
        text = _render(lists, shown, with_preferred=False)
    if _words(text) > max_words:
        text = " ".join(text.split()[:max_words])
    return text


def prompt(
    matched_required: Sequence[str],
    missing_required: Sequence[str],
    matched_preferred: Sequence[str],
    missing_preferred: Sequence[str],
    *,
    max_words: int,
) -> str:
    return PROMPT_TEMPLATE.format(mr=json.dumps(list(matched_required)), xr=json.dumps(list(missing_required)),
                                  mp=json.dumps(list(matched_preferred)), xp=json.dumps(list(missing_preferred)),
                                  max_words=max_words)


def check_reply(reply: str, matched_required: Sequence[str], missing_required: Sequence[str], *,
                max_words: int) -> str | None:
    """R3. Returns the reason the reply is refused, or None if it may be used."""
    text = reply.strip()
    if not text:
        return "empty"
    if _words(text) > max_words:
        return "too_long"
    named = find_skills(text, list(matched_required) + list(missing_required))
    if len(matched_required) + len(missing_required) <= 4:
        if any(s.strip() not in named for s in [*matched_required, *missing_required]):
            return "missing_skill"
    else:
        if matched_required and not any(s.strip() in named for s in matched_required):
            return "missing_skill"
        if missing_required and not any(s.strip() in named for s in missing_required):
            return "missing_skill"
    return None
