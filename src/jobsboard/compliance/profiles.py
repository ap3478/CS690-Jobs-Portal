"""Warden's jurisdiction profiles and keyword lists (docs/design/AG-4.md §4, §6). Source IDs refer
to docs/design/compliance-sources.md (L-n legislation, G-n guidance). No legal review was done (A-9).

A profile is never edited once applications use it: a changed rule gets a new version, and the old
one stays so a frozen application always finds its profile (S-17 R2)."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

from jobsboard.compliance.jurisdiction import Jurisdiction

VERSION_2026_11_15 = "2026-11-15"


@dataclass(frozen=True)
class Profile:
    jurisdiction: Jurisdiction
    version: str
    record_personal_findings: bool  # R6: record date_of_birth, age, marital_status findings
    special_category_action: Literal["redacted", "flagged"]  # R5
    special_category_holds: bool  # R5 / A-17: a finding pauses the run for review
    sources: dict[str, tuple[str, ...]] = field(default_factory=dict)


_SOURCES = {
    "R1": ("L-1", "L-2"),
    "R2": ("L-1", "L-2", "G-1", "G-2"),
    "R3": ("L-1", "L-2"),
    "R4": ("L-1", "L-2"),
    "R5": ("L-1", "L-2", "L-3", "G-5"),
    "R6": ("L-1", "L-2"),
    "R7": ("L-1", "L-2", "L-3"),
    "R8": ("L-1", "L-2", "G-4", "G-6", "G-7"),
    "R9": ("L-1", "L-2", "L-4"),
}

PROFILES: dict[tuple[str, Jurisdiction], Profile] = {
    (VERSION_2026_11_15, Jurisdiction.UK): Profile(
        Jurisdiction.UK, VERSION_2026_11_15, True, "redacted", True, _SOURCES),
    (VERSION_2026_11_15, Jurisdiction.EU): Profile(
        Jurisdiction.EU, VERSION_2026_11_15, True, "redacted", True, _SOURCES),
    (VERSION_2026_11_15, Jurisdiction.OTHER): Profile(
        Jurisdiction.OTHER, VERSION_2026_11_15, False, "flagged", False, _SOURCES),
}

# R5 keywords: whole words or phrases, case-insensitive. A match redacts (UK, EU) or flags (OTHER)
# the whole line. False positives are expected and are seen by a recruiter on review (AG-4 §6.1).
# Words that are common in technical resumes ("race condition", "genetic algorithms", "union type")
# are avoided or written as phrases. Reviewed by Aditya in the build PR.
SPECIAL_CATEGORY_KEYWORDS: dict[str, tuple[str, ...]] = {
    "health": (
        "health", "medical condition", "diabetes", "diabetic", "cancer", "disability", "disabled",
        "chronic illness", "illness", "mental health", "depression", "anxiety disorder", "HIV",
        "epilepsy", "asthma", "pregnant", "pregnancy", "sick leave", "wheelchair", "autism",
        "autistic", "ADHD", "dyslexia", "dyslexic",
    ),
    "racial_or_ethnic_origin": (
        "ethnicity", "ethnic origin", "ethnic background", "racial", "race:",
    ),
    "political_opinions": (
        "political party", "party member", "Labour Party", "Conservative Party", "Liberal Democrats",
        "Democratic Party", "Republican Party", "Sinn Féin", "Fianna Fáil", "Fine Gael",
        "political views", "political opinions",
    ),
    "religious_or_philosophical_beliefs": (
        "religion", "religious", "church", "mosque", "synagogue", "christian", "muslim", "jewish",
        "hindu", "sikh", "buddhist", "atheist", "faith",
    ),
    "trade_union_membership": (
        "trade union", "union member", "union membership", "union representative", "shop steward",
        "labor union", "labour union",
    ),
    "genetic": ("genetic test", "genetic testing", "genetic condition", "DNA test", "genome sequencing"),
    "biometric": ("biometric data", "fingerprint", "facial recognition", "retina scan", "iris scan"),
    "sex_life_or_sexual_orientation": (
        "sexual orientation", "gay", "lesbian", "bisexual", "LGBT", "LGBTQ", "LGBTQ+", "homosexual",
        "heterosexual", "queer",
    ),
    "criminal_offence": (
        "criminal record", "criminal conviction", "conviction", "convicted", "criminal offence",
        "criminal offense", "prison", "imprisoned", "probation", "arrested", "felony", "misdemeanor",
        "spent conviction",
    ),
}


def profile_for(version: str, jurisdiction: Jurisdiction) -> Profile:
    return PROFILES[(version, jurisdiction)]
