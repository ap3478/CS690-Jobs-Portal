"""LLM adapter (plan v2 §3.5; architecture.md R8).

Only Scout (AG-5), Narrator (AG-7) and Warden's optional classifier (AG-4) may use it, and
only with redacted text. The client returns the reply as raw text: checking it against the
expected JSON schema is the calling agent's job (AG-5 R3).

No real provider is wired in yet. Which provider may receive UK and EU applicants' text is
open (Q-13), so the worker runs with no LLM and Scout uses its rules extractor (AG-5 R2).
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


class LLMUnavailable(Exception):
    """Timeout, outage or rate limit: the caller may retry or fall back to rules."""


@dataclass(frozen=True)
class LLMRequest:
    system: str
    prompt: str


@dataclass(frozen=True)
class LLMReply:
    text: str
    model: str


class LLMClient(Protocol):
    model: str

    def complete(self, system: str, prompt: str) -> LLMReply: ...


class ScriptedLLM:
    """Test double: returns queued replies in order and records every request, so a test
    can check exactly what text reached the LLM. A queued exception is raised instead."""

    def __init__(self, *replies: str | Exception, model: str = "scripted-llm") -> None:
        self.model = model
        self._replies = list(replies)
        self.requests: list[LLMRequest] = []

    def complete(self, system: str, prompt: str) -> LLMReply:
        self.requests.append(LLMRequest(system=system, prompt=prompt))
        if not self._replies:
            raise AssertionError("ScriptedLLM has no reply left for this request")
        reply = self._replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return LLMReply(text=reply, model=self.model)
