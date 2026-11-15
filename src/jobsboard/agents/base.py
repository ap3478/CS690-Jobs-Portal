"""Agent contract (docs/design/architecture.md §4.1).

Every stage agent takes a typed Pydantic input and returns an `AgentResult` holding a typed
Pydantic output. Agents are idempotent, never write the audit log (the Conductor records
each step) and never touch another agent's tables.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any, Generic, Protocol, TypeVar

from pydantic import BaseModel

from jobsboard.adapters.clamav import Scanner
from jobsboard.adapters.llm import LLMClient
from jobsboard.adapters.storage import Storage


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
    """What an agent may use besides its input: the outside services. Each is optional; an
    agent that needs one it was not given should return `retry` with a clear reason. An
    agent never gets a database session for another agent's tables.

    `llm` stays None until a provider is approved (Q-13); OCR arrives with S-14 (stretch).
    The worker builds this with `jobsboard.adapters.context.build_context()`, tests with
    `fake_context()`."""

    storage: Storage | None = None
    scanner: Scanner | None = None
    llm: LLMClient | None = None


class Agent(Protocol[InT_contra]):
    """A stage agent. `run` returns `AgentResult[SomeOutputModel]`."""

    name: str

    def run(self, input: InT_contra, ctx: AgentContext) -> AgentResult[Any]: ...
