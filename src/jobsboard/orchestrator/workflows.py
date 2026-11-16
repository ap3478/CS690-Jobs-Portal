"""Workflow definitions are plain data (architecture.md §4.2): a list of steps, each naming
its agent and how to build that agent's input.

Each step's input is built by the Conductor from the run's subject id and the stored outputs
of the earlier steps (architecture.md D4), so no agent reads another agent's tables. Whether
a run's subject still exists is asked of the workflow before every step (R6, D5).
"""
from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from enum import Enum
from typing import Any

from pydantic import BaseModel
from sqlalchemy.orm import Session

from jobsboard.agents.base import Agent

# Earlier steps' outputs in this run, by step name, as stored JSON.
StepOutputs = Mapping[str, dict[str, Any]]
InputBuilder = Callable[[str, StepOutputs], BaseModel]
SubjectExists = Callable[[Session, str], bool]


class WorkflowKind(str, Enum):
    """The final-phase workflows. Each is registered when its agents are built."""

    DOCUMENT = "document"
    POSTING_CHANGE = "posting_change"
    ERASURE = "erasure"
    STAGE_CHANGED = "stage_changed"
    NOTIFICATION = "notification"  # AG-8: one run per notification event


class WorkflowError(Exception):
    """Base class for Conductor errors."""


class UnknownWorkflow(WorkflowError):
    def __init__(self, name: str) -> None:
        super().__init__(f"unknown workflow: {name}")
        self.name = name


class InvalidWorkflow(WorkflowError):
    pass


@dataclass(frozen=True)
class Step:
    name: str
    agent: Agent[Any]
    build_input: InputBuilder


@dataclass(frozen=True)
class Workflow:
    name: str
    steps: tuple[Step, ...]
    subject_exists: SubjectExists

    def __post_init__(self) -> None:
        names = [s.name for s in self.steps]
        if not names:
            raise InvalidWorkflow(f"workflow {self.name} has no steps")
        if len(set(names)) != len(names):
            raise InvalidWorkflow(f"workflow {self.name} repeats a step name")

    def step(self, name: str) -> Step:
        for s in self.steps:
            if s.name == name:
                return s
        raise InvalidWorkflow(f"workflow {self.name} has no step {name}")

    def next_step(self, name: str) -> str | None:
        names = [s.name for s in self.steps]
        i = names.index(name)
        return names[i + 1] if i + 1 < len(names) else None


_REGISTRY: dict[str, Workflow] = {}


def register(workflow: Workflow) -> Workflow:
    """Add a workflow. Registering a different definition under a used name is an error."""
    existing = _REGISTRY.get(workflow.name)
    if existing is not None and existing is not workflow:
        raise InvalidWorkflow(f"workflow {workflow.name} is already registered")
    _REGISTRY[workflow.name] = workflow
    return workflow


def registered_names() -> frozenset[str]:
    return frozenset(_REGISTRY)


def get_workflow(name: str) -> Workflow:
    try:
        return _REGISTRY[name]
    except KeyError:
        raise UnknownWorkflow(name) from None
