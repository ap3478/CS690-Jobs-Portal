"""S-1 HTTP API (docs/design/S-1.md §4). Applications are stored in PostgreSQL."""
from __future__ import annotations

from collections.abc import Iterator
from dataclasses import asdict
from typing import Annotated

from fastapi import Depends, FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, StrictStr, field_validator

from jobsboard.db.engine import transaction
from jobsboard.db.stores import SqlApplicationStore
from jobsboard.pipeline import (
    Application,
    ApplicationNotFound,
    ApplicationRepository,
    InvalidTransition,
    Stage,
    move_stage,
)

app = FastAPI(title="Internal Jobs Board")


def get_store() -> Iterator[ApplicationRepository]:
    """One PostgreSQL transaction per request: committed on success, rolled back if the
    request raises (including a refused move), so a failed request changes nothing (S-1.md R4)."""
    with transaction() as session:
        yield SqlApplicationStore(session)


Store = Annotated[ApplicationRepository, Depends(get_store)]


class CreateApplicationBody(BaseModel):
    applicant_id: StrictStr

    @field_validator("applicant_id")
    @classmethod
    def not_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("applicant_id must not be empty")  # S-1.md §4, §5
        return v


class MoveStageBody(BaseModel):
    to_stage: Stage


@app.exception_handler(ApplicationNotFound)
def _not_found(_: Request, exc: ApplicationNotFound) -> JSONResponse:
    # S-1.md §4: unknown application id returns 404 and changes nothing (R4).
    return JSONResponse(
        status_code=404,
        content={"detail": {"error": "application_not_found", "application_id": exc.application_id}},
    )


@app.exception_handler(InvalidTransition)
def _invalid_transition(_: Request, exc: InvalidTransition) -> JSONResponse:
    # S-1.md R2 and §4: a refused move returns 409 naming both stages.
    return JSONResponse(
        status_code=409,
        content={"detail": {
            "error": "invalid_transition",
            "from_stage": exc.from_stage.value,
            "to_stage": exc.to_stage.value,
        }},
    )


def _to_json(a: Application) -> dict:
    d = asdict(a)
    d["stage"] = a.stage.value
    return d


@app.post("/postings/{posting_id}/applications", status_code=201)
def create_application(posting_id: str, body: CreateApplicationBody, store: Store) -> dict:
    return _to_json(store.create(posting_id, body.applicant_id))


@app.post("/applications/{application_id}/stage")
def change_stage(application_id: str, body: MoveStageBody, store: Store) -> dict:
    return _to_json(move_stage(store, application_id, body.to_stage))


@app.get("/postings/{posting_id}/pipeline")
def pipeline(posting_id: str, store: Store) -> dict:
    stages: dict[str, list[str]] = {s.value: [] for s in Stage}
    for a in store.list_for_posting(posting_id):
        stages[a.stage.value].append(a.application_id)
    return {"posting_id": posting_id, "stages": stages}
