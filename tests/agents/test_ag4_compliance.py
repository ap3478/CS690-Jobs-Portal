"""Contract tests for AG-4 Warden (docs/design/AG-4.md §6, §9), added by the build task. The
acceptance tests are AC-24 and AC-25 in tests/test_s16_compliance.py."""
from __future__ import annotations

import re
import uuid
from datetime import UTC, date, datetime
from pathlib import Path

import pytest

from jobsboard.agents.base import AgentContext, AgentStatus
from jobsboard.agents.compliance import ComplianceAgent, ComplianceInput, retention_until
from jobsboard.compliance.detect import detect
from jobsboard.compliance.jurisdiction import Jurisdiction
from jobsboard.compliance.notice import llm_allowed_for
from jobsboard.compliance.profiles import PROFILES, SPECIAL_CATEGORY_KEYWORDS
from jobsboard.db.documents import compliance_findings, create_document, get_document
from jobsboard.db.engine import transaction
from jobsboard.db.models import ApplicationRow

UK, EU, OTHER = Jurisdiction.UK, Jurisdiction.EU, Jurisdiction.OTHER


def red(text: str, name: str = "Alex Morgan") -> str:
    return detect(text, name).redacted_text


# --- R4 direct identifiers (§6.1) --------------------------------------------------------------


@pytest.mark.parametrize(("line", "gone", "token"), [
    ("Email: alex.morgan+jobs@example.co.uk", "alex.morgan+jobs@example.co.uk", "[EMAIL]"),
    ("https://alexmorgan.dev/portfolio", "alexmorgan.dev", "[URL]"),
    ("linkedin.com/in/alexmorgan", "alexmorgan", "[URL]"),
    ("github.com/amorgan", "amorgan", "[URL]"),
    ("Phone: +44 20 7946 0958", "7946 0958", "[PHONE]"),
    ("Call (555) 123-4567", "123-4567", "[PHONE]"),
    ("Mobile 087 123 4567", "123 4567", "[PHONE]"),
    ("NI number: AB 12 34 56 C", "12 34 56", "[NATIONAL ID]"),
    ("SSN 123-45-6789", "123-45-6789", "[NATIONAL ID]"),
    ("PPS 1234567T", "1234567T", "[NATIONAL ID]"),
])
def test_identifiers_become_typed_tokens(line, gone, token):
    out = red(line)
    assert gone not in out and token in out


@pytest.mark.parametrize("line", [
    "10 Downing Street", "221B Baker Street, London", "Flat 2, London SW1A 2AA", "Dublin D02 X285",
    "Springfield, IL 62704", "1600 Pennsylvania Avenue",
])
def test_address_lines_are_replaced_whole(line):
    assert red(line) == "[ADDRESS]"


def test_the_applicants_name_and_its_parts_are_redacted_case_insensitively():
    out = red("ALEX MORGAN\nThanks, Alex. Ms morgan led the team. Al is not a part.", "Alex Morgan")
    assert out == "[NAME]\nThanks, [NAME]. Ms [NAME] led the team. Al is not a part."


@pytest.mark.parametrize("line", [
    "Skills: Java 8, Python 3, SQL", "2019 - 2021 Senior Engineer", "Reduced latency by 35%",
    "Led a team of 12 engineers", "Released version 2.10.3",
])
def test_ordinary_resume_lines_are_untouched(line):
    assert red(line) == line


# --- R6 date of birth, age, marital status ---------------------------------------------------


@pytest.mark.parametrize("line", ["Date of birth: 3 March 1990", "DOB: 3 March 1990", "D.O.B. 03/03/1990",
                                  "Born 1990 in Leeds"])
def test_labelled_dates_of_birth(line):
    d = detect(line, "Alex Morgan")
    assert "1990" not in d.redacted_text and "[DATE OF BIRTH]" in d.redacted_text
    assert d.personal_kinds == {"date_of_birth"}


def test_unlabelled_dates_are_left_alone():
    assert red("Joined on 3 March 2019") == "Joined on 3 March 2019"


@pytest.mark.parametrize(("line", "kind"), [
    ("Age: 34", "age"), ("I am 34 years old", "age"),
    ("Marital status: married", "marital_status"), ("Married, two children", "marital_status"),
    ("Single", "marital_status"),
])
def test_age_and_marital_status(line, kind):
    d = detect(line, "Alex Morgan")
    assert d.personal_kinds == {kind} and line not in d.redacted_text


def test_single_sign_on_is_not_marital_status():
    assert detect("Single sign-on with SAML", "Alex Morgan").personal_kinds == frozenset()


# --- R5 special category (§6.1) -----------------------------------------------------------------


@pytest.mark.parametrize(("line", "kind"), [
    ("Health: I have type 1 diabetes.", "health"),
    ("Health informatics project lead", "health"),  # a known false positive, held for review (§7)
    ("Ethnicity: White Irish", "racial_or_ethnic_origin"),
    ("Member of the Labour Party", "political_opinions"),
    ("Volunteer at my local church", "religious_or_philosophical_beliefs"),
    ("Trade union representative 2018-2020", "trade_union_membership"),
    ("Took a genetic test for a condition", "genetic"),
    ("My fingerprint data was collected", "biometric"),
    ("Chair of the LGBTQ+ network", "sex_life_or_sexual_orientation"),
    ("I have a spent conviction", "criminal_offence"),
])
def test_each_special_category_kind_redacts_the_whole_line(line, kind):
    d = detect(line, "Alex Morgan")
    assert kind in d.special_kinds
    assert d.redacted_text == "[SPECIAL CATEGORY]"
    assert d.special_category_text == line  # kept for profiles that only flag (OTHER)


@pytest.mark.parametrize("line", ["Fixed a race condition in the scheduler", "Built genetic algorithms",
                                  "TypeScript union types", "Project Unite migration"])
def test_technical_words_are_not_special_category(line):
    assert detect(line, "Alex Morgan").special_kinds == frozenset()


def test_every_kind_has_keywords():
    assert set(SPECIAL_CATEGORY_KEYWORDS) == {
        "health", "racial_or_ethnic_origin", "political_opinions", "religious_or_philosophical_beliefs",
        "trade_union_membership", "genetic", "biometric", "sex_life_or_sexual_orientation", "criminal_offence"}
    assert all(SPECIAL_CATEGORY_KEYWORDS.values())


# --- profiles ---------------------------------------------------------------------------------


def test_profiles_exist_for_every_jurisdiction_and_differ_as_designed():
    def shape(j):
        p = PROFILES[("2026-11-15", j)]
        return p.special_category_action, p.special_category_holds, p.record_personal_findings

    assert shape(UK) == shape(EU) == ("redacted", True, True)
    assert shape(OTHER) == ("flagged", False, False)


def test_every_profile_source_id_exists_in_compliance_sources():
    doc = (Path(__file__).resolve().parents[2] / "docs/design/compliance-sources.md").read_text()
    known = set(re.findall(r"^\| ([LG]-\d+) ", doc, re.MULTILINE))
    for profile in PROFILES.values():
        for rule, ids in profile.sources.items():
            assert ids and set(ids) <= known, (profile.jurisdiction, rule, ids)


# --- R7, R8 -----------------------------------------------------------------------------------


def test_retention_is_the_utc_close_date_plus_180_days():
    closed = datetime(2026, 11, 15, 23, 30, tzinfo=UTC)
    assert retention_until(closed, UK) == date(2027, 5, 14)
    assert retention_until(None, EU) is None


def test_llm_is_allowed_only_with_a_suitable_provider(monkeypatch):
    from jobsboard import settings

    assert [llm_allowed_for(j) for j in (UK, EU, OTHER)] == [False, False, False]
    monkeypatch.setattr(settings, "LLM_PROVIDERS", [{"name": "x", "uk_eu_approved": False}])
    assert [llm_allowed_for(j) for j in (UK, EU, OTHER)] == [False, False, True]
    monkeypatch.setattr(settings, "LLM_PROVIDERS", [{"name": "x", "uk_eu_approved": True}])
    assert [llm_allowed_for(j) for j in (UK, EU, OTHER)] == [True, True, True]


# --- the agent (R3, R5, R6, R10) --------------------------------------------------------------

RESUME = "\n".join(["{name}", "Email: someone@example.com", "Date of birth: 3 March 1990",
                    "Health: I have type 1 diabetes.", "Skills: Java, SQL"])


@pytest.fixture
def document(new_application):
    def _make(applicant_email: str = "applicant.uk@example.com") -> tuple[str, str]:
        _, application_id = new_application(applicant_email)
        document_id = uuid.uuid4().hex
        with transaction() as s:
            create_document(s, document_id=document_id, application_id=application_id, filename="cv.docx",
                            declared_content_type=None, upload_key=f"uploads/{document_id}", size=1,
                            sha256="0" * 64, uploaded_at=datetime.now(UTC))
        return application_id, document_id
    return _make


def _run(application_id: str, document_id: str, text: str = RESUME.format(name="x")):
    return ComplianceAgent().run(ComplianceInput(document_id=document_id, application_id=application_id, text=text),
                                 AgentContext())


def test_uk_redacts_records_and_holds(document):
    application_id, document_id = document("applicant.uk@example.com")  # US posting, UK applicant: UK
    result = _run(application_id, document_id)
    assert result.status is AgentStatus.NEEDS_REVIEW and result.reason == "special_category"
    out = result.output
    assert out.jurisdiction is UK and "diabetes" not in out.redacted_text
    assert {(f.kind, f.action) for f in out.findings} == {("date_of_birth", "redacted"), ("health", "redacted")}
    assert (out.retention_until, out.llm_allowed) == (None, False)


def test_other_flags_special_category_and_records_no_personal_findings(document):
    application_id, document_id = document("applicant.us@example.com")
    result = _run(application_id, document_id)
    assert result.status is AgentStatus.OK
    assert "diabetes" in result.output.redacted_text and "1990" not in result.output.redacted_text
    assert [(f.kind, f.action) for f in result.output.findings] == [("health", "flagged")]


def test_findings_never_hold_the_matched_value(document):
    application_id, document_id = document()
    _run(application_id, document_id)
    with transaction() as s:
        stored = compliance_findings(s, document_id)
    assert all("diabetes" not in k + a and "1990" not in k + a for k, a in stored)


def test_without_a_notice_the_run_is_rejected(document):
    application_id, document_id = document()
    with transaction() as s:
        s.get(ApplicationRow, application_id).notice_ack_at = None
    result = _run(application_id, document_id)
    assert (result.status, result.reason) == (AgentStatus.REJECT, "no_notice")


def test_a_rerun_returns_the_stored_result_and_keeps_one_set_of_findings(document):
    application_id, document_id = document()
    first = _run(application_id, document_id)
    again = _run(application_id, document_id, text="something else entirely")
    assert again.output.redacted_text == first.output.redacted_text and again.status is first.status
    with transaction() as s:
        assert len(compliance_findings(s, document_id)) == 2
        assert get_document(s, document_id).redacted_text == first.output.redacted_text


def test_closing_the_posting_sets_retention_and_warden_keeps_it(document, sign_in):
    from fastapi.testclient import TestClient

    from jobsboard.api import app

    application_id, document_id = document()
    with transaction() as s:
        posting_id = s.get(ApplicationRow, application_id).posting_id
    sign_in(TestClient(app)).post(f"/postings/{posting_id}/close")
    with transaction() as s:
        kept = s.get(ApplicationRow, application_id).retention_until
    assert kept is not None
    assert _run(application_id, document_id).output.retention_until == kept
