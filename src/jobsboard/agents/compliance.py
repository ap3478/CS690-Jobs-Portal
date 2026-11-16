"""AG-4 Warden (compliance): redact, find and flag per the application's frozen jurisdiction
profile (docs/design/AG-4.md §6). The text is personal data: it is never logged or put in a reason.
Warden never changes the application's stage (R9)."""
from __future__ import annotations

import logging
from datetime import UTC, date, datetime, timedelta

from pydantic import BaseModel

from jobsboard import settings
from jobsboard.agents.base import AgentContext, AgentResult, AgentStatus
from jobsboard.auth.models import UserRow
from jobsboard.compliance.detect import detect
from jobsboard.compliance.jurisdiction import Jurisdiction
from jobsboard.compliance.notice import llm_allowed_for
from jobsboard.compliance.profiles import Profile, profile_for
from jobsboard.db.documents import compliance_findings, get_document, save_compliance
from jobsboard.db.engine import transaction
from jobsboard.db.models import ApplicationRow
from jobsboard.db.postings import PostingRow

log = logging.getLogger(__name__)


class ComplianceInput(BaseModel):
    document_id: str
    application_id: str
    text: str


class Finding(BaseModel):
    kind: str
    action: str


class ComplianceResult(BaseModel):
    document_id: str
    application_id: str
    jurisdiction: Jurisdiction
    redacted_text: str
    findings: list[Finding]
    retention_until: date | None
    llm_allowed: bool


def retention_until(closed_at: datetime | None, jurisdiction: Jurisdiction) -> date | None:
    """R7: the UTC date the posting closed plus the jurisdiction's retention days; None while open."""
    if closed_at is None:
        return None
    return closed_at.astimezone(UTC).date() + timedelta(days=settings.RETENTION_DAYS[jurisdiction.value])


def _findings(profile: Profile, personal: frozenset[str], special: frozenset[str]) -> list[tuple[str, str]]:
    found: list[tuple[str, str]] = []
    if profile.record_personal_findings:  # R6
        found += [(kind, "redacted") for kind in sorted(personal)]
    found += [(kind, profile.special_category_action) for kind in sorted(special)]  # R5
    return found


def _status(profile: Profile, findings: list[tuple[str, str]]) -> AgentStatus:
    """A-17: any R5 finding holds UK and EU applications; R6 findings never hold."""
    special = any(kind not in ("date_of_birth", "age", "marital_status") for kind, _ in findings)
    return AgentStatus.NEEDS_REVIEW if profile.special_category_holds and special else AgentStatus.OK


class ComplianceAgent:
    name = "compliance"

    def run(self, input: ComplianceInput, ctx: AgentContext) -> AgentResult[ComplianceResult]:
        with transaction() as s:
            application = s.get(ApplicationRow, input.application_id)
            document = get_document(s, input.document_id)
            if application is None or document is None:  # erased meanwhile; the Conductor cancels (R6)
                return AgentResult[ComplianceResult](status=AgentStatus.RETRY, reason="subject missing")
            if application.notice_ack_at is None:  # R3: only rows made before S-17
                return AgentResult[ComplianceResult](status=AgentStatus.REJECT, reason="no_notice")

            jurisdiction = Jurisdiction(application.jurisdiction)
            profile = profile_for(application.compliance_profile_version, jurisdiction)
            posting = s.get(PostingRow, application.posting_id)
            keep_until = retention_until(posting.closed_at, jurisdiction)
            llm_allowed = llm_allowed_for(jurisdiction)

            if document.redacted_text is not None:  # R10: already done for this frozen profile
                redacted, findings = document.redacted_text, compliance_findings(s, input.document_id)
            else:
                applicant = s.get(UserRow, application.applicant_id)
                detection = detect(input.text, applicant.display_name)
                findings = _findings(profile, detection.personal_kinds, detection.special_kinds)
                redacted = (detection.redacted_text if profile.special_category_action == "redacted"
                            else detection.special_category_text)
                save_compliance(s, input.document_id, redacted_text=redacted, findings=findings)
            application.retention_until, application.llm_allowed = keep_until, llm_allowed

        status = _status(profile, findings)
        log.info("compliance done for document %s: %s, %d findings, %s",
                 input.document_id, jurisdiction.value, len(findings), status.value)
        return AgentResult[ComplianceResult](
            status=status,
            reason="special_category" if status is AgentStatus.NEEDS_REVIEW else None,
            output=ComplianceResult(
                document_id=input.document_id, application_id=input.application_id, jurisdiction=jurisdiction,
                redacted_text=redacted, findings=[Finding(kind=k, action=a) for k, a in findings],
                retention_until=keep_until, llm_allowed=llm_allowed,
            ),
        )
