"""Warden's detection rules (docs/design/AG-4.md §6.1; D2: rules only). Pure functions: no I/O.

Each line of the text is handled on its own, in the order R4 (direct identifiers), R6 (date of
birth, age, marital status), R5 (special-category and criminal-offence data). Matches become typed
tokens; offsets and matched values are never kept or returned.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from jobsboard.compliance.profiles import SPECIAL_CATEGORY_KEYWORDS

# --- R4: direct identifiers --------------------------------------------------------------------

_EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", re.IGNORECASE)
_URL = re.compile(r"https?://\S+|\b(?:www\.)?(?:linkedin\.com/in|github\.com)/\S+", re.IGNORECASE)
_NINO = re.compile(r"\b[A-CEGHJ-PR-TW-Z]{2} ?\d{2} ?\d{2} ?\d{2} ?[A-D]\b", re.IGNORECASE)
_SSN = re.compile(r"\b\d{3}-\d{2}-\d{4}\b")
_PPS = re.compile(r"\b\d{7}[A-W][A-IW]?\b", re.IGNORECASE)
# A phone candidate: digits with spaces, dots, dashes and parentheses, optionally starting with +.
_PHONE = re.compile(r"(?<![\w+])\+?\(?\d[\d\s().-]*\d(?!\w)")
_PHONE_DIGITS = range(9, 16)

_US_STATES = (
    "AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM "
    "NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY"
).split()
_ADDRESS = (
    re.compile(r"\b[A-Z]{1,2}\d[A-Z\d]? ?\d[A-Z]{2}\b"),  # UK postcode
    re.compile(r"\b[AC-FHKNPRTV-Y]\d[\dW] ?[AC-FHKNPRTV-Y\d]{4}\b"),  # Irish Eircode
    re.compile(r"\b(?:" + "|".join(_US_STATES) + r"),? \d{5}(?:-\d{4})?\b"),  # US state and ZIP
    re.compile(r"^\d+[A-Za-z]? (?:[A-Z][\w'.-]* ){1,4}(?:Street|St|Road|Rd|Avenue|Ave|Lane|Drive|Way)\b"),
)

# --- R6: date of birth, age, marital status ----------------------------------------------------

_DOB = re.compile(r"(\bDOB\b|\bD\.O\.B\.?|\bDate of birth\b|\bBorn\b)\s*[:\-]?\s*\S.*$", re.IGNORECASE)
_AGE = re.compile(r"\bAge\s*[:\-]\s*\d{1,3}\b|\b\d{1,3}\s+years?\s+old\b", re.IGNORECASE)
_MARITAL = re.compile(
    r"\b(?:Marital|Family|Civil) status\b|^(?:Married|Divorced|Widowed|Single)(?:$|[,.;:]| with\b| and\b)",
    re.IGNORECASE,
)

NAME, EMAIL, URL, PHONE, ADDRESS, NATIONAL_ID = (
    "[NAME]", "[EMAIL]", "[URL]", "[PHONE]", "[ADDRESS]", "[NATIONAL ID]")
DATE_OF_BIRTH, AGE, MARITAL_STATUS, SPECIAL_CATEGORY = (
    "[DATE OF BIRTH]", "[AGE]", "[MARITAL STATUS]", "[SPECIAL CATEGORY]")


@dataclass(frozen=True)
class Detection:
    """The redacted text and which R6 and R5 kinds were found (kinds only, never values).
    `special_category_text` is the text with R4 and R6 applied but R5 lines kept, for profiles
    that only flag R5 (OTHER)."""
    redacted_text: str
    special_category_text: str
    personal_kinds: frozenset[str]
    special_kinds: frozenset[str]


def _name_pattern(display_name: str) -> re.Pattern[str] | None:
    parts = [display_name.strip()] + [p for p in re.split(r"[\s\-]+", display_name) if len(re.sub(r"\W", "", p)) >= 3]
    parts = sorted({p for p in parts if p}, key=len, reverse=True)
    if not parts:
        return None
    return re.compile(r"(?<!\w)(?:" + "|".join(re.escape(p) for p in parts) + r")(?!\w)", re.IGNORECASE)


def _phone(match: re.Match[str]) -> str:
    digits = sum(c.isdigit() for c in match.group())
    return PHONE if digits in _PHONE_DIGITS else match.group()


def redact_identifiers(line: str, name: re.Pattern[str] | None) -> str:
    """R4 for one line. An address line becomes `[ADDRESS]` as a whole."""
    if any(p.search(line) for p in _ADDRESS):
        return ADDRESS
    line = _EMAIL.sub(EMAIL, line)
    line = _URL.sub(URL, line)
    for pattern in (_NINO, _SSN, _PPS):
        line = pattern.sub(NATIONAL_ID, line)
    line = _PHONE.sub(_phone, line)
    if name is not None:
        line = name.sub(NAME, line)
    return line


def redact_personal_details(line: str) -> tuple[str, set[str]]:
    """R6 for one line: labelled date of birth, age, marital status."""
    kinds: set[str] = set()
    if _MARITAL.search(line):
        return MARITAL_STATUS, {"marital_status"}
    dob = _DOB.search(line)
    if dob:
        line = line[: dob.start()] + dob.group(1) + ": " + DATE_OF_BIRTH
        kinds.add("date_of_birth")
    line, n = _AGE.subn(AGE, line)
    if n:
        kinds.add("age")
    return line, kinds


def special_category_kinds(line: str) -> set[str]:
    """R5 for one line: the kinds whose keywords appear as whole words or phrases."""
    return {kind for kind, pattern in _SPECIAL.items() if pattern.search(line)}


_SPECIAL = {
    kind: re.compile(r"(?<!\w)(?:" + "|".join(re.escape(w) for w in words) + r")(?!\w)", re.IGNORECASE)
    for kind, words in SPECIAL_CATEGORY_KEYWORDS.items()
}


def detect(text: str, display_name: str) -> Detection:
    name = _name_pattern(display_name)
    redacted: list[str] = []
    flagged: list[str] = []
    personal: set[str] = set()
    special: set[str] = set()
    for line in text.split("\n"):
        line = redact_identifiers(line, name)
        line, kinds = redact_personal_details(line)
        personal |= kinds
        found = special_category_kinds(line)
        special |= found
        flagged.append(line)
        redacted.append(SPECIAL_CATEGORY if found else line)
    return Detection("\n".join(redacted), "\n".join(flagged), frozenset(personal), frozenset(special))
