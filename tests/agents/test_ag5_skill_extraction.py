"""Contract tests for AG-5 Scout (docs/design/AG-5.md §6, §7, §9), written in the design step before
any Scout code existed. Not built yet, so the whole module is skipped with a reason naming AG-5. Do
not delete or weaken these tests; remove the skip only when Scout is built, with Aditya's approval."""
from __future__ import annotations

import json
import uuid
from datetime import UTC, datetime, timedelta

import pytest

pytestmark = pytest.mark.skip(reason="AG-5 Scout not built yet")

RESUME = "Skills: Java, Spring\nBoot, SQL\nC++ and JavaScript on the side"


def _agent():
    from jobsboard.agents.skill_extraction import SkillExtractionAgent

    return SkillExtractionAgent()


def _ctx(llm=None):
    from jobsboard.agents.base import AgentContext

    return AgentContext(llm=llm)


def _input(application_id: str, document_id: str, text: str = RESUME, llm_allowed: bool = False):
    from jobsboard.agents.skill_extraction import SkillInput

    return SkillInput(document_id=document_id, application_id=application_id, redacted_text=text,
                      llm_allowed=llm_allowed)


@pytest.fixture
def clean_resume(new_application):
    """`clean_resume(required, preferred)` -> (application_id, add_document). `add_document(minutes)`
    adds a clean document uploaded `minutes` after a fixed time and returns its id."""
    from jobsboard.auth.admin import get_user_by_email
    from jobsboard.db.documents import create_document, mark_clean
    from jobsboard.db.engine import transaction
    from jobsboard.db.models import ApplicationRow
    from jobsboard.db.postings import create_posting
    from jobsboard.postings import make_draft

    def _make(required=("Java", "Spring Boot", "C"), preferred=("Kubernetes", "SQL")):
        _, application_id = new_application("applicant.us@example.com")
        with transaction() as s:
            draft = make_draft("Scout check", "x", "Mid", "New York", "us-nyc", list(required), list(preferred))
            posting = create_posting(s, draft, get_user_by_email(s, "recruiter.us@example.com").id,
                                     now=lambda: datetime.now(UTC))
            s.get(ApplicationRow, application_id).posting_id = posting["posting_id"]
        base = datetime(2026, 11, 16, 9, 0, tzinfo=UTC)

        def add_document(minutes: int = 0) -> str:
            document_id = uuid.uuid4().hex
            with transaction() as s:
                create_document(s, document_id=document_id, application_id=application_id, filename="cv.docx",
                                declared_content_type=None, upload_key=f"uploads/{document_id}", size=1,
                                sha256="0" * 64, uploaded_at=base + timedelta(minutes=minutes))
                mark_clean(s, document_id, storage_key=f"clean/{document_id}", engine_version="test",
                           now=datetime.now(UTC))
            return document_id
        return application_id, add_document
    return _make


def _rows(application_id: str) -> list[tuple[str, str, str]]:
    from sqlalchemy import text

    from jobsboard.db.engine import transaction

    with transaction() as s:
        return [tuple(r) for r in s.execute(text(
            "SELECT skill, source, document_id FROM application_skills WHERE application_id = :a ORDER BY skill"),
            {"a": application_id})]


# --- R2, R4, R5: the rules extractor ------------------------------------------------------------


def test_rules_find_posting_skills_in_posting_order(clean_resume):
    from jobsboard.agents.base import AgentStatus

    application_id, add = clean_resume()
    document_id = add()
    result = _agent().run(_input(application_id, document_id), _ctx())
    assert result.status is AgentStatus.OK
    out = result.output
    assert (out.current, out.source, out.prompt_version) == (True, "rules", None)
    # "C" is found in "C++" (S-4 R6 accepts it); "Java" is not found in "JavaScript"; no Kubernetes.
    assert [s.name for s in out.skills] == ["Java", "Spring Boot", "C", "SQL"]
    assert [s.normalized for s in out.skills] == ["java", "spring boot", "c", "sql"]
    assert {r[1] for r in _rows(application_id)} == {"rules"}


def test_llm_is_not_called_when_not_allowed_or_not_configured(clean_resume):
    from jobsboard.adapters.llm import ScriptedLLM

    application_id, add = clean_resume()
    llm = ScriptedLLM()
    _agent().run(_input(application_id, add(), llm_allowed=False), _ctx(llm))
    assert llm.requests == []
    out = _agent().run(_input(application_id, add(1), llm_allowed=True), _ctx(None)).output
    assert out.source == "rules"


# --- R3, R4: the LLM extractor ------------------------------------------------------------------


def test_llm_result_is_grounded_in_the_posting_and_the_text(clean_resume):
    from jobsboard.adapters.llm import ScriptedLLM

    application_id, add = clean_resume()
    reply = json.dumps({"skills": ["java", "Kubernetes", "Python", "SQL", "SQL"], "note": "extra keys ignored"})
    llm = ScriptedLLM(f"```json\n{reply}\n```")
    out = _agent().run(_input(application_id, add(), llm_allowed=True), _ctx(llm)).output
    # java: kept in the posting's spelling; Kubernetes: not in the text; Python: not on the posting.
    assert [s.name for s in out.skills] == ["Java", "SQL"]
    assert (out.source, out.prompt_version) == ("llm", "ag5-v1")
    prompt = llm.requests[0].prompt
    assert "Spring Boot" in prompt and RESUME in prompt


@pytest.mark.parametrize("bad", ["not json", "[]", '{"skills": null}', '{"other": []}', '{"skills": [1]}'])
def test_two_bad_replies_fall_back_to_rules(clean_resume, bad):
    from jobsboard.adapters.llm import LLMUnavailable, ScriptedLLM

    application_id, add = clean_resume()
    llm = ScriptedLLM(bad, LLMUnavailable("timeout"))
    result = _agent().run(_input(application_id, add(), llm_allowed=True), _ctx(llm))
    assert result.status.value == "ok"
    assert (result.output.source, result.output.prompt_version) == ("rules", None)
    assert [s.name for s in result.output.skills] == ["Java", "Spring Boot", "C", "SQL"]
    assert len(llm.requests) == 2


def test_an_empty_llm_list_is_a_valid_answer(clean_resume):
    from jobsboard.adapters.llm import ScriptedLLM

    application_id, add = clean_resume()
    out = _agent().run(_input(application_id, add(), llm_allowed=True), _ctx(ScriptedLLM('{"skills": []}'))).output
    assert (out.skills, out.source) == ([], "llm")


# --- R6, R7, R8 ---------------------------------------------------------------------------------


def test_an_older_resume_is_not_current_and_writes_nothing(clean_resume):
    application_id, add = clean_resume()
    older, newer = add(0), add(5)
    _agent().run(_input(application_id, newer), _ctx())
    before = _rows(application_id)
    out = _agent().run(_input(application_id, older, text="Kubernetes only"), _ctx()).output
    assert (out.current, out.skills, out.source) == (False, [], None)
    assert _rows(application_id) == before and {r[2] for r in before} == {newer}


def test_a_rerun_returns_the_stored_result_without_extracting(clean_resume):
    from jobsboard.adapters.llm import ScriptedLLM

    application_id, add = clean_resume()
    document_id = add()
    first = _agent().run(_input(application_id, document_id), _ctx()).output
    llm = ScriptedLLM()
    again = _agent().run(_input(application_id, document_id, text="nothing", llm_allowed=True), _ctx(llm)).output
    assert again == first and llm.requests == []


def test_a_newer_resume_with_no_skills_clears_the_older_rows(clean_resume):
    application_id, add = clean_resume()
    _agent().run(_input(application_id, add(0)), _ctx())
    out = _agent().run(_input(application_id, add(5), text="No matching words here"), _ctx()).output
    assert (out.current, out.skills, out.source) == (True, [], "rules")
    assert _rows(application_id) == []


def test_a_posting_with_no_skills(clean_resume):
    application_id, add = clean_resume(required=(), preferred=())
    out = _agent().run(_input(application_id, add()), _ctx()).output
    assert (out.skills, out.source, out.current) == ([], "rules", True)


def test_a_missing_document_is_retried_for_the_conductor_to_cancel(clean_resume):
    application_id, _ = clean_resume()
    result = _agent().run(_input(application_id, uuid.uuid4().hex), _ctx())
    assert (result.status.value, result.reason) == ("retry", "subject missing")


# --- R9 privacy ---------------------------------------------------------------------------------


def test_logs_never_contain_the_text(clean_resume, caplog):
    application_id, add = clean_resume()
    with caplog.at_level("DEBUG"):
        _agent().run(_input(application_id, add(), text=RESUME + "\nsecret-marker-123"), _ctx())
    assert "secret-marker-123" not in caplog.text
