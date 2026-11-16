"""AG-5 Scout (skill extraction): which of the posting's skills the current resume shows
(docs/design/AG-5.md §6). Reads only Warden's redacted text. The text, the prompt and the LLM's
reply are personal data: they are never logged."""
from __future__ import annotations

import json
import logging
import re
from collections.abc import Sequence
from datetime import UTC, datetime
from typing import Literal

from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from jobsboard.adapters.llm import LLMClient
from jobsboard.agents.base import AgentContext, AgentResult, AgentStatus
from jobsboard.db.documents import documents_of, get_document
from jobsboard.db.engine import transaction
from jobsboard.db.models import ApplicationRow
from jobsboard.db.postings import get_posting
from jobsboard.db.skills import replace_skills, stored_extraction
from jobsboard.postings import PostingNotFound
from jobsboard.scoring import find_skills

log = logging.getLogger(__name__)

PROMPT_VERSION = "ag5-v1"
LLM_ATTEMPTS = 2
SYSTEM_PROMPT = (
    "You check a resume against a job posting's skills. Answer only with JSON of the form "
    '{"skills": [...]}, listing the posting skills that the resume shows. Use only skills from the '
    "given list, spelled as given. Do not add any other skill."
)
PROMPT_TEMPLATE = "Posting skills (JSON list):\n{skills}\n\nResume text:\n{text}\n"
_FENCE = re.compile(r"^```(?:json)?\s*\n?(.*?)\n?```$", re.DOTALL | re.IGNORECASE)


class SkillInput(BaseModel):
    document_id: str
    application_id: str
    redacted_text: str
    llm_allowed: bool


class Skill(BaseModel):
    name: str
    normalized: str


class Skills(BaseModel):
    document_id: str
    application_id: str
    current: bool
    skills: list[Skill]
    source: Literal["rules", "llm"] | None
    prompt_version: str | None


def normalize(skill: str) -> str:
    """R5 (A-5)."""
    return skill.strip().casefold()


class LLMExtractionFailed(Exception):
    """R3: two failed LLM calls; the caller uses the rules extractor."""


class RulesExtractor:
    def extract(self, text: str, posting_skills: Sequence[str]) -> list[str]:
        found = find_skills(text, posting_skills)
        return [s.strip() for s in posting_skills if s.strip() in found]


class LLMExtractor:
    def __init__(self, client: LLMClient) -> None:
        self._client = client

    def extract(self, text: str, posting_skills: Sequence[str]) -> list[str]:
        prompt = PROMPT_TEMPLATE.format(skills=json.dumps([s.strip() for s in posting_skills]), text=text)
        for _ in range(LLM_ATTEMPTS):
            try:
                reply = self._client.complete(SYSTEM_PROMPT, prompt).text
            except Exception:  # noqa: BLE001 - R3: any failure of the call counts
                continue
            answer = _parse(reply)
            if answer is not None:
                return _ground(answer, text, posting_skills)
        raise LLMExtractionFailed


def _parse(reply: str) -> list[str] | None:
    """R3: a JSON object with a list of strings under "skills", optionally in one code fence."""
    body = reply.strip()
    fenced = _FENCE.match(body)
    if fenced:
        body = fenced.group(1).strip()
    try:
        value = json.loads(body)
    except ValueError:
        return None
    if not isinstance(value, dict) or not isinstance(value.get("skills"), list):
        return None
    if not all(isinstance(item, str) for item in value["skills"]):
        return None
    return value["skills"]


def _ground(answer: list[str], text: str, posting_skills: Sequence[str]) -> list[str]:
    """R4: keep a posting skill only if the LLM named it and it occurs in the text."""
    named = {normalize(a) for a in answer}
    return [s.strip() for s in posting_skills if normalize(s) in named and find_skills(text, [s])]


def is_current(s: Session, application_id: str, document_id: str) -> bool:
    """R6 (S-8 D2): the latest clean document by (uploaded_at, id). Gauge reuses this."""
    clean = [d for d in documents_of(s, application_id) if d.scan_status == "clean"]
    return bool(clean) and max(clean, key=lambda d: (d.uploaded_at, d.id)).id == document_id


def _in_order(posting_skills: Sequence[str], found: dict[str, str]) -> list[Skill]:
    """Posting order (required, then preferred), the posting's spelling."""
    return [Skill(name=s.strip(), normalized=normalize(s)) for s in posting_skills if normalize(s) in found]


class SkillExtractionAgent:
    name = "skill_extraction"

    def run(self, input: SkillInput, ctx: AgentContext) -> AgentResult[Skills]:
        def result(current: bool, skills: list[Skill], source: str | None, version: str | None) -> AgentResult[Skills]:
            log.info("skill extraction for document %s: current=%s source=%s skills=%d",
                     input.document_id, current, source, len(skills))
            return AgentResult[Skills](status=AgentStatus.OK, output=Skills(
                document_id=input.document_id, application_id=input.application_id, current=current,
                skills=skills, source=source, prompt_version=version))

        with transaction() as s:  # R9, R6, R7
            application = s.get(ApplicationRow, input.application_id)
            if application is None or get_document(s, input.document_id) is None:
                return AgentResult[Skills](status=AgentStatus.RETRY, reason="subject missing")
            try:
                posting = get_posting(s, application.posting_id)
            except PostingNotFound:
                return AgentResult[Skills](status=AgentStatus.RETRY, reason="subject missing")
            posting_skills = list(posting["required_skills"]) + list(posting["preferred_skills"])
            if not is_current(s, input.application_id, input.document_id):
                return result(False, [], None, None)
            stored = stored_extraction(s, input.application_id, input.document_id)
            if stored is not None:
                return result(True, _in_order(posting_skills, stored.skills), stored.source, stored.prompt_version)

        # R2 to R4, R8: outside any transaction, so no lock is held during an LLM call.
        source, version = "rules", None
        if not posting_skills:
            found: list[str] = []
        elif input.llm_allowed and ctx.llm is not None:
            try:
                found = LLMExtractor(ctx.llm).extract(input.redacted_text, posting_skills)
                source, version = "llm", PROMPT_VERSION
            except LLMExtractionFailed:
                log.info("skill extraction for document %s: llm_fallback", input.document_id)
                found = RulesExtractor().extract(input.redacted_text, posting_skills)
        else:
            found = RulesExtractor().extract(input.redacted_text, posting_skills)

        skills = _in_order(posting_skills, {normalize(f): f for f in found})
        with transaction() as s:  # R6 again under the application's row lock, then R7's write
            s.execute(select(ApplicationRow).where(ApplicationRow.application_id == input.application_id)
                      .with_for_update())
            if not is_current(s, input.application_id, input.document_id):
                return result(False, [], None, None)
            replace_skills(s, input.application_id, input.document_id,
                           skills=[(k.name, k.normalized) for k in skills], source=source, prompt_version=version,
                           now=datetime.now(UTC))
        return result(True, skills, source, version)
