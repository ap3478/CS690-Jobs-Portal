"""Seed data: `python -m jobsboard.seed` (Phase 0 step 5).

A fictional company, Example Group, with a US headquarters and UK and EU offices (A-8), and
a few staff to sign in as. Emails use example.com, a domain reserved for examples. Every
seeded account gets the password in JOBSBOARD_SEED_PASSWORD; there is no built-in password.
Running the seed again changes nothing: it creates what is missing and never resets a
password.
"""
from __future__ import annotations

import sys
from dataclasses import dataclass

from sqlalchemy.orm import Session

from jobsboard.auth.admin import add_user, get_user_by_email, update_user, upsert_office
from jobsboard.auth.models import Role
from jobsboard.db.engine import transaction
from jobsboard.settings import seed_password

# (id, name, country, legal entity, transfer basis to the US headquarters; A-16).
OFFICES = [
    ("us-nyc", "New York (HQ)", "US", "Example Group Inc.", None),
    ("uk-lon", "London", "GB", "Example Group UK Limited",
     "the UK International Data Transfer Agreement (an intra-group agreement)"),
    ("ie-dub", "Dublin", "IE", "Example Group Ireland Limited",
     "the EU Standard Contractual Clauses (an intra-group agreement)"),
]

# (email, name, role, office, manager email). Managers come before the people they manage.
USERS = [
    ("recruiter.us@example.com", "Riley Recruiter", Role.RECRUITER, "us-nyc", None),
    ("recruiter.uk@example.com", "Robin Recruiter", Role.RECRUITER, "uk-lon", None),
    ("manager.us@example.com", "Morgan Manager", Role.HIRING_MANAGER, "us-nyc", None),
    ("applicant.us@example.com", "Alex Applicant", Role.APPLICANT, "us-nyc", "manager.us@example.com"),
    ("applicant.uk@example.com", "Sam Applicant", Role.APPLICANT, "uk-lon", None),
    ("applicant.ie@example.com", "Jordan Applicant", Role.APPLICANT, "ie-dub", None),
    # backend-design.md §3.4: IT/support, reads the workflow observability view only.
    ("support.admin@example.com", "Casey Support", Role.SUPPORT_ADMIN, "us-nyc", None),
]


@dataclass(frozen=True)
class SeedReport:
    offices_created: int
    users_created: int
    users_updated: int


def seed(s: Session, password: str) -> SeedReport:
    offices = sum(upsert_office(s, *office) for office in OFFICES)
    created = updated = 0
    for email, name, role, office, manager in USERS:
        if get_user_by_email(s, email) is None:
            add_user(s, email, name, role, office, password, manager)
            created += 1
        else:
            updated += update_user(s, email, name, role, office, manager)
    return SeedReport(offices, created, updated)


def main() -> int:
    password = seed_password()
    if not password:
        print("JOBSBOARD_SEED_PASSWORD is not set (see .env.example).", file=sys.stderr)
        return 2
    with transaction() as s:
        report = seed(s, password)
    print(
        f"offices created: {report.offices_created}, users created: {report.users_created}, "
        f"users updated: {report.users_updated}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
