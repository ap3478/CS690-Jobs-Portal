"""S-1 status pipeline domain (docs/design/S-1.md)."""
from __future__ import annotations

import uuid
from dataclasses import dataclass, replace
from enum import Enum
from typing import Protocol


class Stage(str, Enum):
    APPLIED = "Applied"
    SCREENED = "Screened"
    INTERVIEW = "Interview"
    OFFER = "Offer"
    REJECTED = "Rejected"
    WITHDRAWN = "Withdrawn"  # S-10 (A-21): final, like Rejected


@dataclass(frozen=True)
class Application:
    application_id: str
    posting_id: str
    applicant_id: str
    stage: Stage


class PipelineError(Exception):
    """Base class for S-1 domain errors (S-1.md D4)."""


class ApplicationNotFound(PipelineError):
    def __init__(self, application_id: str) -> None:
        super().__init__(f"application not found: {application_id}")
        self.application_id = application_id


class InvalidTransition(PipelineError):
    def __init__(self, from_stage: Stage, to_stage: Stage) -> None:
        super().__init__(f"invalid transition: {from_stage.value} -> {to_stage.value}")
        self.from_stage = from_stage
        self.to_stage = to_stage


# R1 transition table (S-1.md §6). Moves out of Offer are a non-goal until OQ-1 (Q-3) is answered.
_ALLOWED: dict[Stage, frozenset[Stage]] = {
    Stage.APPLIED: frozenset({Stage.SCREENED, Stage.REJECTED, Stage.WITHDRAWN}),
    Stage.SCREENED: frozenset({Stage.INTERVIEW, Stage.REJECTED, Stage.WITHDRAWN}),
    Stage.INTERVIEW: frozenset({Stage.OFFER, Stage.REJECTED, Stage.WITHDRAWN}),
    Stage.OFFER: frozenset({Stage.WITHDRAWN}),  # a declined offer (A-21); a rescinded one is Q-3
    Stage.REJECTED: frozenset(),
    Stage.WITHDRAWN: frozenset(),
}

# S-10 §4: closed applications take no uploads and are left out of the ranked list.
CLOSED_STAGES = frozenset({Stage.REJECTED, Stage.WITHDRAWN})


def allowed_next(stage: Stage) -> frozenset[Stage]:
    return _ALLOWED[stage]


class ApplicationRepository(Protocol):
    """What `move_stage` and the API need from a store: in memory, or PostgreSQL
    (`jobsboard.db.stores.SqlApplicationStore`)."""

    def create(self, posting_id: str, applicant_id: str) -> Application: ...

    def get(self, application_id: str) -> Application: ...

    def list_for_posting(self, posting_id: str) -> list[Application]: ...

    def save(self, app: Application) -> None: ...


class ApplicationStore:
    """In-memory store (S-1.md D3). Dict insertion order gives creation order.

    The API uses the PostgreSQL store from the final phase on; this one stays for pure
    domain use and as the reference behaviour.
    """

    def __init__(self) -> None:
        self._apps: dict[str, Application] = {}

    def create(self, posting_id: str, applicant_id: str) -> Application:
        app = Application(
            application_id=uuid.uuid4().hex,
            posting_id=posting_id,
            applicant_id=applicant_id,
            stage=Stage.APPLIED,
        )
        self._apps[app.application_id] = app
        return app

    def get(self, application_id: str) -> Application:
        try:
            return self._apps[application_id]
        except KeyError:
            raise ApplicationNotFound(application_id) from None

    def list_for_posting(self, posting_id: str) -> list[Application]:
        return [a for a in self._apps.values() if a.posting_id == posting_id]

    def save(self, app: Application) -> None:
        self._apps[app.application_id] = app


def move_stage(store: ApplicationRepository, application_id: str, to_stage: Stage) -> Application:
    current = store.get(application_id)
    if to_stage not in allowed_next(current.stage):
        raise InvalidTransition(current.stage, to_stage)
    moved = replace(current, stage=to_stage)
    store.save(moved)
    return moved
