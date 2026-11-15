"""Agent contract (docs/design/architecture.md §4.1).

Every stage agent takes a typed Pydantic input and returns an `AgentResult` holding a typed
Pydantic output. Agents are idempotent, never write the audit log (the Conductor records
each step) and never touch another agent's tables.
"""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Generic, Protocol, TypeVar

from pydantic import BaseModel


class AgentStatus(str, Enum):
    OK = "ok"
    RETRY = "retry"  # temporary failure; the Conductor tries again later (R2)
    REJECT = "reject"  # the input is unacceptable, e.g. malware; ends the run (R3)
    NEEDS_REVIEW = "needs_review"  # a person must look; pauses the run (R4)


InT_contra = TypeVar("InT_contra", bound=BaseModel, contravariant=True)
OutT = TypeVar("OutT", bound=BaseModel)


class AgentResult(BaseModel, Generic[OutT]):
    status: AgentStatus
    output: OutT | None = None
    reason: str | None = None


@dataclass(frozen=True)
class AgentContext:
    """What an agent may use besides its input. Adapters (storage, scanner, OCR, LLM) are
    added in Phase 0 step 4; an agent never gets a session for another agent's tables."""

    adapters: Mapping[str, Any] = field(default_factory=dict)


class Agent(Protocol[InT_contra]):
    """A stage agent. `run` returns `AgentResult[SomeOutputModel]`."""

    name: str

    def run(self, input: InT_contra, ctx: AgentContext) -> AgentResult[Any]: ...
