"""Which data-protection rules apply to an application (S-17 §4, D3; AG-4 R1). Domain only."""
from __future__ import annotations

import re
from enum import Enum


class Jurisdiction(str, Enum):
    UK = "UK"
    EU = "EU"
    OTHER = "OTHER"


# The 27 EU member states plus Iceland, Liechtenstein and Norway, as of 2026-11-15 (S-17 §4).
EU_MEMBERS = frozenset(
    "AT BE BG HR CY CZ DK EE FI FR DE GR HU IE IT LV LT LU MT NL PL PT RO SK SI ES SE".split()
)
EEA_COUNTRIES = EU_MEMBERS | {"IS", "LI", "NO"}
# D3: aliases and places treated as UK (fail-safe).
_UK_CODES = frozenset({"GB", "UK", "JE", "GG", "IM", "GI"})
_EEA_ALIASES = frozenset({"EL"})  # the EU's own code for Greece
_TWO_LETTERS = re.compile(r"^[A-Z]{2}$")


def of_country(country: str | None) -> Jurisdiction:
    """GB (and its aliases) -> UK; an EEA code -> EU; any other two letters -> OTHER; anything else,
    including None and empty, -> EU (fail-safe)."""
    code = (country or "").strip().upper()
    if code in _UK_CODES:
        return Jurisdiction.UK
    if code in EEA_COUNTRIES or code in _EEA_ALIASES:
        return Jurisdiction.EU
    if _TWO_LETTERS.match(code):
        return Jurisdiction.OTHER
    return Jurisdiction.EU


def resolve(applicant_country: str | None, posting_country: str | None) -> Jurisdiction:
    """The stricter of the two; UK and EU outrank OTHER; between UK and EU, the posting's."""
    applicant, posting = of_country(applicant_country), of_country(posting_country)
    if posting is not Jurisdiction.OTHER:
        return posting
    return applicant
