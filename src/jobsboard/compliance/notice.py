"""The privacy notice shown before applying (S-17 §4, R3, R4; AG-4 R3). Pure: the caller reads the
office rows and settings."""
from __future__ import annotations

import hashlib
from dataclasses import dataclass

from jobsboard.compliance.jurisdiction import Jurisdiction, resolve

PROFILE_VERSION = "2026-11-15"


@dataclass(frozen=True)
class Controller:
    legal_entity: str
    office_name: str
    contact_email: str


@dataclass(frozen=True)
class Notice:
    notice_version: str
    jurisdiction: Jurisdiction
    controller: Controller
    text: str

    def as_json(self, posting_id: str) -> dict:
        return {
            "posting_id": posting_id,
            "jurisdiction": self.jurisdiction.value,
            "notice_version": self.notice_version,
            "controller": {"legal_entity": self.controller.legal_entity,
                           "office_name": self.controller.office_name,
                           "contact_email": self.controller.contact_email},
            "text": self.text,
        }


def llm_allowed_for(jurisdiction: Jurisdiction) -> bool:
    """AG-4 R8: UK and EU need a provider marked `uk_eu_approved`; OTHER needs any provider. None
    is configured yet (Q-13), so this is False for everyone."""
    from jobsboard import settings

    providers = settings.LLM_PROVIDERS
    if jurisdiction is Jurisdiction.OTHER:
        return bool(providers)
    return any(p.get("uk_eu_approved") is True for p in providers)


def notice_for(posting_office, applicant_office, *, llm_allowed: bool, retention_days: int,
               contact_email: str) -> Notice:
    """`posting_office` and `applicant_office` are office rows (`name`, `country`, `legal_entity`,
    `transfer_basis`). One English template for every jurisdiction (R4)."""
    jurisdiction = resolve(applicant_office.country, posting_office.country)
    entity = posting_office.legal_entity
    recipients = "recruiters and hiring managers, and Example Group's US headquarters"
    if llm_allowed:
        recipients += ", and an AI service provider that reads your resume with personal details removed"
    if jurisdiction is Jurisdiction.OTHER:
        transfers = "None: this application is handled within Example Group's offices outside the UK and the EU."
    else:
        basis = posting_office.transfer_basis or "a transfer agreement"
        transfers = f"Your data is transferred to Example Group's US headquarters under {basis}."
    text = (
        f"Privacy notice for internal applications\n\n"
        f"Who is responsible: {entity} ({posting_office.name} office). "
        f"Questions about your data: {contact_email}.\n"
        f"Why we use your data: to consider you for this internal vacancy.\n"
        f"Lawful basis: legitimate interests - filling vacancies with suitable internal candidates.\n"
        f"Who sees it: {recipients}.\n"
        f"Transfers: {transfers}\n"
        f"How long we keep it: {retention_days} days after the posting closes, then it is deleted.\n"
        f"Automated processing: skills are extracted from your resume automatically to help rank "
        f"applicants; a recruiter makes every decision.\n"
        f"Your rights: you can ask for your application data to be erased at any time.\n"
    )
    version = PROFILE_VERSION + ":" + hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]
    return Notice(version, jurisdiction, Controller(entity, posting_office.name, contact_email), text)
