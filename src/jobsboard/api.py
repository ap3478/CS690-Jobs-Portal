"""HTTP API: S-1 pipeline (docs/design/S-1.md §4), sign-in, and the S-18 workflow page.

Applications are stored in PostgreSQL. Moving a stage, the pipeline view and the workflow
page are recruiter-only (Phase 0 step 5). S-7: an applicant applies as themselves and lists
their own applications.
S-6 postings: create and close (recruiter), the board and posting detail (any signed-in user).
S-4: a recruiter reads an application's fit score and skill lists.
S-8: an applicant uploads a resume; applicants and recruiters list documents; a recruiter downloads."""
from __future__ import annotations

import json
import logging
import uuid
from collections.abc import AsyncIterator, Callable, Iterator
from contextlib import asynccontextmanager
from dataclasses import asdict
from datetime import UTC, datetime
from typing import Annotated, Any
from urllib.parse import quote

from fastapi import BackgroundTasks, Depends, FastAPI, File, Query, Request, Response, UploadFile
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, StrictStr
from sqlalchemy import select
from starlette.background import BackgroundTask

import jobsboard.orchestrator.document_workflow  # noqa: F401  (registers the document workflow)
import jobsboard.orchestrator.erasure_workflow  # noqa: F401  (registers the erasure workflow)
import jobsboard.orchestrator.notification_workflow  # noqa: F401  (registers the notification workflow)
from jobsboard import storage_alerts
from jobsboard.adapters.clamav import ClamdScanner
from jobsboard.adapters.mail import Mailer, build_mailer
from jobsboard.adapters.storage import FileTooLarge, LocalDiskStorage, ObjectNotFound, StorageFull
from jobsboard.applications import (
    AlreadyApplied,
    NoticeNotAcknowledged,
    PostingNotOpen,
    applications_of,
    current_notice,
)
from jobsboard.applications import apply as apply_to_posting
from jobsboard.auth.models import Role
from jobsboard.auth.web import (
    CurrentUser,
    Forbidden,
    InvalidCredentials,
    NotSignedIn,
    Recruiter,
    SignedInUser,
    SupportAdmin,
    TooManyAttempts,
    forbidden_response,
    invalid_credentials_response,
    not_signed_in_response,
    require_role,
    too_many_attempts_response,
)
from jobsboard.auth.web import router as auth_router
from jobsboard.comparison import comparison
from jobsboard.db import documents as document_store
from jobsboard.db import postings as posting_store
from jobsboard.db.engine import transaction
from jobsboard.db.models import ApplicationRow
from jobsboard.db.postings import PostingRow
from jobsboard.db.scores import ScoreRow, score_view
from jobsboard.db.stores import SqlApplicationStore
from jobsboard.documents import (
    CONTENT_TYPES,
    MAX_DOCUMENTS,
    REFUSAL_MESSAGES,
    ApplicationClosed,
    DocumentNotFound,
    TooManyDocuments,
    clean_filename,
    derive_status,
)
from jobsboard.erasure import ErasurePending, ErasureRequestNotFound, request_erasure, request_for
from jobsboard.logging_setup import configure as configure_logging
from jobsboard.notifications import notifications_for
from jobsboard.orchestrator import health as agent_health
from jobsboard.orchestrator.models import RunStatus, WorkflowRunRow
from jobsboard.orchestrator.observability import overview as workflow_overview
from jobsboard.orchestrator.runner import RunNotFound, RunNotPaused
from jobsboard.orchestrator.runner import approve as approve_held
from jobsboard.orchestrator.runner import refuse as refuse_held
from jobsboard.orchestrator.runner import start as start_workflow
from jobsboard.orchestrator.views import run_view, runs_for_subjects
from jobsboard.orchestrator.workflows import WorkflowKind
from jobsboard.pipeline import (
    CLOSED_STAGES,
    Application,
    ApplicationNotFound,
    ApplicationRepository,
    InvalidTransition,
    Stage,
    move_stage,
)
from jobsboard.postings import InvalidPosting, OfficeNotFound, PostingNotFound, make_draft
from jobsboard.ranking import Candidate, rank_applicants
from jobsboard.settings import clamd_settings, health_settings, mail_settings, storage_settings

log = logging.getLogger(__name__)

@asynccontextmanager
async def _lifespan(_: FastAPI) -> AsyncIterator[None]:
    """When the server starts (uvicorn), send jobsboard.* INFO lines to stderr (docker compose logs
    app). Not at import, so tests keep the default levels."""
    configure_logging()
    yield


app = FastAPI(title="Internal Jobs Board", lifespan=_lifespan)
app.include_router(auth_router)


@app.exception_handler(NotSignedIn)
def _not_signed_in(_: Request, __: NotSignedIn) -> JSONResponse:
    return not_signed_in_response()


@app.exception_handler(Forbidden)
def _forbidden(_: Request, __: Forbidden) -> JSONResponse:
    return forbidden_response()


@app.exception_handler(InvalidCredentials)
def _invalid_credentials(_: Request, __: InvalidCredentials) -> JSONResponse:
    return invalid_credentials_response()


@app.exception_handler(TooManyAttempts)
def _too_many_attempts(_: Request, exc: TooManyAttempts) -> JSONResponse:
    return too_many_attempts_response(exc.retry_after_seconds)  # login-limit.md §4


def get_store() -> Iterator[ApplicationRepository]:
    """One PostgreSQL transaction per request: committed on success, rolled back if the
    request raises (including a refused move), so a failed request changes nothing (S-1.md R4)."""
    with transaction() as session:
        yield SqlApplicationStore(session)


Store = Annotated[ApplicationRepository, Depends(get_store)]
Applicant = Annotated[SignedInUser, Depends(require_role(Role.APPLICANT))]
# S-11: the comparison view is for recruiters and the posting's assigned hiring manager.
RecruiterOrManager = Annotated[SignedInUser, Depends(require_role(Role.RECRUITER, Role.HIRING_MANAGER))]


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


@app.post("/applications/{application_id}/stage")
def change_stage(
    application_id: str, body: MoveStageBody, store: Store, _user: Recruiter
) -> dict:
    with transaction() as session:
        _not_being_erased(session, application_id)  # S-9 D6
    moved = move_stage(store, application_id, body.to_stage)
    if moved.stage is Stage.WITHDRAWN:  # S-10 §5: who withdrew is logged, not stored
        log.info("application %s withdrawn by a recruiter", application_id)
    return _to_json(moved)


@app.post("/applications/{application_id}/withdraw")
def withdraw_application(application_id: str, store: Store, user: Applicant) -> dict:
    """S-10 §4: the applicant withdraws their own application. 401, 403, 404 (missing, not theirs,
    or being erased: one body), then 409 from a final stage. Any body is ignored."""
    with transaction() as session:
        row = session.get(ApplicationRow, application_id)
        if row is None or row.applicant_id != user.id or row.erasure_requested_at is not None:
            raise ApplicationNotFound(application_id)
    moved = move_stage(store, application_id, Stage.WITHDRAWN)
    log.info("application %s withdrawn by its applicant", application_id)
    return _to_json(moved)


@app.get("/postings/{posting_id}/pipeline")
def pipeline(posting_id: str, store: Store, _user: Recruiter) -> dict:
    stages: dict[str, list[str]] = {s.value: [] for s in Stage}
    for a in store.list_for_posting(posting_id):
        stages[a.stage.value].append(a.application_id)
    return {"posting_id": posting_id, "stages": stages}


@app.get("/postings/{posting_id}/ranked")
def ranked(posting_id: str, _user: Recruiter) -> list[dict[str, Any]]:
    """S-3 §4, D4 to D6: the posting's applications ranked (recruiter only). Rejected ones are left
    out; unscored ones follow the ranked ones, earliest applied first. Stages are never changed."""
    with transaction() as session:
        posting = posting_store.get_posting(session, posting_id)  # 404 posting_not_found
        rows = session.execute(
            select(ApplicationRow, ScoreRow)
            .outerjoin(ScoreRow, ScoreRow.application_id == ApplicationRow.application_id)
            .where(ApplicationRow.posting_id == posting_id,
                   ApplicationRow.stage.notin_([s.value for s in CLOSED_STAGES]),  # S-3 D6, S-10 R5
                   ApplicationRow.erasure_requested_at.is_(None))  # S-9 D6
        ).all()
    scored = [Candidate(application_id=a.application_id,
                        skills=frozenset(s.matched_required) | frozenset(s.matched_preferred),
                        fit_score=s.fit_score, applied_at=a.applied_at)
              for a, s in rows if s is not None]
    unscored = sorted((a for a, s in rows if s is None), key=lambda a: (a.applied_at, a.application_id))
    return [asdict(e) for e in rank_applicants(frozenset(posting["required_skills"]), scored)] + [
        {"application_id": a.application_id, "fit_score": None, "meets_minimum": None, "flag": None,
         "missing_required": []}
        for a in unscored
    ]


@app.get("/applications/{application_id}/workflow")
def workflow(application_id: str, _user: Recruiter) -> dict:
    """S-18 workflow page data: every run for the application with each step attempt's
    status, attempt number, error and timings (architecture.md §4.4). Recruiter-only."""
    with transaction() as session:
        row = session.get(ApplicationRow, application_id)
        if row is None or row.erasure_requested_at is not None:  # S-9 D6
            raise ApplicationNotFound(application_id)
        subjects = [application_id] + [d.id for d in document_store.documents_of(session, application_id)]
        return {"application_id": application_id, "runs": runs_for_subjects(session, subjects)}


@app.exception_handler(RunNotFound)
def _run_not_found(_: Request, exc: RunNotFound) -> JSONResponse:
    return JSONResponse(status_code=404, content={"detail": {"error": "run_not_found", "run_id": exc.run_id}})


@app.exception_handler(RunNotPaused)
def _run_not_paused(_: Request, exc: RunNotPaused) -> JSONResponse:
    return JSONResponse(status_code=409, content={"detail": {
        "error": "run_not_paused", "run_id": exc.run_id, "status": exc.status}})


def _reviewable(run_id: str) -> None:
    """S-18 review: 404 for an unknown run, or one whose document's application is being erased."""
    with transaction() as session:
        run = session.get(WorkflowRunRow, run_id)
        if run is None:
            raise RunNotFound(run_id)
        document = document_store.get_document(session, run.subject_id)
        if document is not None:
            application = session.get(ApplicationRow, document.application_id)
            if application is None or application.erasure_requested_at is not None:  # S-9 D6
                raise RunNotFound(run_id)


@app.post("/workflow-runs/{run_id}/approve")
def approve_run(run_id: str, user: Recruiter) -> dict:
    """S-18, architecture R4: a recruiter approves a run held for review; it continues with the
    next step (the worker runs it). 404 unknown or being erased; 409 not paused."""
    _reviewable(run_id)
    approve_held(run_id, reviewer=user.id)
    with transaction() as session:
        return run_view(session, run_id)


@app.post("/workflow-runs/{run_id}/refuse")
def refuse_run(run_id: str, user: Recruiter) -> dict:
    """S-18, architecture R4: a recruiter refuses a held run; it ends as rejected."""
    _reviewable(run_id)
    refuse_held(run_id, reviewer=user.id)
    with transaction() as session:
        return run_view(session, run_id)


# --- support admin observability (docs/backend-design.md §3.4) -------------------------------


@app.get("/admin/workflow-runs")
def admin_workflow_runs(
    _user: SupportAdmin,
    workflow: WorkflowKind | None = None,
    status: RunStatus | None = None,
    since: datetime | None = None,
    limit: Annotated[int, Query(ge=1, le=200)] = 50,
) -> dict:
    """E8 (INV-16): every workflow run with each agent step's state, attempts and timings, a
    summary and per-agent statistics. Support admin only; read-only; no outputs or hashes."""
    with transaction() as session:
        return workflow_overview(session, workflow=workflow, status=status, since=since, limit=limit)


# --- S-6 postings (docs/design/S-6.md) -------------------------------------------------------


def get_clock() -> Callable[[], datetime]:
    """The UTC clock (S-6 D8); tests may override it with app.dependency_overrides."""
    return lambda: datetime.now(UTC)


Clock = Annotated[Callable[[], datetime], Depends(get_clock)]


def get_scanner_ping() -> Callable[[], None]:
    """E9's ClamAV PING with a short timeout; tests may override it with app.dependency_overrides."""
    clam = clamd_settings()
    return ClamdScanner(clam.host, clam.port, health_settings().ping_timeout_seconds).ping


@app.get("/admin/health")
def admin_health(
    _user: SupportAdmin, now: Clock, ping: Annotated[Callable[[], None], Depends(get_scanner_ping)]
) -> dict:
    """E9 (INV-17): each agent's health and the services they depend on. Support admin only."""
    cfg = storage_settings()
    storage = LocalDiskStorage(cfg.directory, cfg.max_bytes, cfg.max_file_bytes)
    with transaction() as session:
        return agent_health.check(session, now=now(), ping_scanner=ping, storage=storage,
                                  warn_percent=mail_settings().warn_percent, cfg=health_settings())


class PostingBody(BaseModel):
    title: StrictStr
    description: StrictStr
    level: StrictStr
    location: StrictStr
    office_id: StrictStr
    required_skills: list[StrictStr] = []
    preferred_skills: list[StrictStr] = []
    hiring_manager_email: StrictStr | None = None  # S-11 §4


class HiringManagerBody(BaseModel):
    """S-11 §4: the key is required; null clears the assignment."""

    hiring_manager_email: StrictStr | None


@app.exception_handler(InvalidPosting)
def _invalid_posting(_: Request, exc: InvalidPosting) -> JSONResponse:
    return JSONResponse(
        status_code=422,
        content={"detail": {"error": "invalid_posting", "field": exc.field, "reason": exc.reason}},
    )


@app.exception_handler(PostingNotFound)
def _posting_not_found(_: Request, exc: PostingNotFound) -> JSONResponse:
    return JSONResponse(
        status_code=404, content={"detail": {"error": "posting_not_found", "posting_id": exc.posting_id}}
    )


@app.exception_handler(OfficeNotFound)
def _office_not_found(_: Request, exc: OfficeNotFound) -> JSONResponse:
    return JSONResponse(
        status_code=404, content={"detail": {"error": "office_not_found", "office_id": exc.office_id}}
    )


@app.post("/postings", status_code=201)
def create_posting(body: PostingBody, user: Recruiter, now: Clock) -> dict:
    draft = make_draft(
        body.title, body.description, body.level, body.location, body.office_id,
        body.required_skills, body.preferred_skills,
    )
    with transaction() as session:
        manager_id = posting_store.hiring_manager_id_for(session, body.hiring_manager_email)  # S-11: 422
        return posting_store.create_posting(session, draft, user.id, now=now, hiring_manager_id=manager_id)


@app.get("/postings")
def board(_user: CurrentUser) -> dict:
    with transaction() as session:
        return {"postings": posting_store.list_open(session)}


@app.get("/postings/{posting_id}")
def posting_detail(posting_id: str, user: CurrentUser) -> dict:
    with transaction() as session:  # S-11 §4: the hiring manager is shown to recruiters only
        return posting_store.get_posting(session, posting_id, with_manager=user.role is Role.RECRUITER)


@app.put("/postings/{posting_id}/hiring-manager")
def assign_hiring_manager(posting_id: str, body: HiringManagerBody, _user: Recruiter) -> dict:
    """S-11 §4: set, change or clear; 401, 403, 404, then 422 for an unusable email."""
    with transaction() as session:
        if session.get(PostingRow, posting_id) is None:
            raise PostingNotFound(posting_id)
        manager_id = posting_store.hiring_manager_id_for(session, body.hiring_manager_email)
        return posting_store.set_hiring_manager(session, posting_id, manager_id)


@app.get("/postings/{posting_id}/comparison")
def posting_comparison(posting_id: str, user: RecruiterOrManager) -> dict:
    """S-11 §4: shortlisted candidates side by side; the assigned manager or a recruiter."""
    with transaction() as session:
        return comparison(session, posting_id, viewer_id=user.id, viewer_role=user.role)


@app.post("/postings/{posting_id}/close")
def close_posting(posting_id: str, _user: Recruiter, now: Clock) -> dict:
    with transaction() as session:
        return posting_store.close_posting(session, posting_id, now=now)


# --- S-7 apply (docs/design/S-7.md) ----------------------------------------------------------



async def apply_body(request: Request) -> dict[str, Any]:
    """S-7 §4 / S-17 §4: the body may be absent or any JSON object, with or without a Content-Type;
    only `notice_acknowledged` and `notice_version` are read. Anything else is FastAPI's 422."""
    raw = await request.body()
    if not raw.strip():
        return {}
    try:
        value = json.loads(raw)
    except ValueError:
        raise RequestValidationError(
            [{"type": "json_invalid", "loc": ("body",), "msg": "JSON decode error", "input": {}}]
        ) from None
    if not isinstance(value, dict):
        raise RequestValidationError(
            [{"type": "dict_type", "loc": ("body",), "msg": "Input should be a JSON object", "input": value}]
        )
    return value


@app.exception_handler(NoticeNotAcknowledged)
def _notice_not_acknowledged(_: Request, exc: NoticeNotAcknowledged) -> JSONResponse:
    return JSONResponse(status_code=422, content={"detail": {
        "error": "notice_not_acknowledged", "posting_id": exc.posting_id,
        "notice": exc.notice.as_json(exc.posting_id)}})


@app.get("/postings/{posting_id}/privacy-notice")
def privacy_notice(posting_id: str, user: CurrentUser) -> dict:
    """S-17 §4: the notice the caller would acknowledge to apply to this posting."""
    with transaction() as session:
        posting = session.get(PostingRow, posting_id)
        if posting is None:
            raise PostingNotFound(posting_id)
        return current_notice(session, posting, user.id).as_json(posting_id)


@app.exception_handler(AlreadyApplied)
def _already_applied(_: Request, exc: AlreadyApplied) -> JSONResponse:
    return JSONResponse(status_code=409, content={"detail": {
        "error": "already_applied", "posting_id": exc.posting_id, "application_id": exc.application_id,
    }})


@app.exception_handler(PostingNotOpen)
def _posting_closed(_: Request, exc: PostingNotOpen) -> JSONResponse:
    return JSONResponse(
        status_code=409, content={"detail": {"error": "posting_closed", "posting_id": exc.posting_id}}
    )


@app.post("/postings/{posting_id}/applications", status_code=201)
def apply(
    posting_id: str,
    user: Applicant,
    now: Clock,
    body: Annotated[dict[str, Any], Depends(apply_body)],  # after sign-in and role (S-7 R7)
) -> dict:
    with transaction() as session:
        application = apply_to_posting(
            session, posting_id, user.id, now=now,
            notice_acknowledged=body.get("notice_acknowledged") is True,
            notice_version=body.get("notice_version") if isinstance(body.get("notice_version"), str) else None,
        )
        row = session.get(ApplicationRow, application.application_id)
        return {**_to_json(application), "applied_at": row.applied_at.astimezone(UTC).isoformat(),
                "jurisdiction": row.jurisdiction}


@app.get("/me/notifications")
def my_notifications(user: CurrentUser) -> dict:
    """S-5 §4: the caller's own notifications, newest first; list only (D3)."""
    with transaction() as session:
        return {"notifications": notifications_for(session, user.id)}


@app.get("/me/applications")
def my_applications(user: CurrentUser) -> dict:
    with transaction() as session:
        mine = applications_of(session, user.id)
    return {"applications": [a.as_json() for a in mine]}


# --- S-9 right to erasure (docs/design/S-9.md) ---------------------------------------------


@app.exception_handler(ErasurePending)
def _erasure_pending(_: Request, exc: ErasurePending) -> JSONResponse:
    return JSONResponse(status_code=409, content={"detail": {
        "error": "erasure_pending", "application_id": exc.application_id}})


@app.exception_handler(ErasureRequestNotFound)
def _erasure_request_not_found(_: Request, exc: ErasureRequestNotFound) -> JSONResponse:
    return JSONResponse(status_code=404, content={"detail": {
        "error": "erasure_request_not_found", "request_id": exc.request_id}})


@app.post("/applications/{application_id}/erasure", status_code=202)
def request_application_erasure(application_id: str, user: Applicant, now: Clock) -> dict:
    """S-9 §4, D3: the applicant's own application, at any stage (D5). A pending request is
    returned as it is (R6)."""
    with transaction() as session:
        row = session.get(ApplicationRow, application_id)
        if row is None or row.applicant_id != user.id:
            raise ApplicationNotFound(application_id)
    return request_erasure(application_id, user_id=user.id, origin="applicant", now=now).as_json()


@app.get("/erasure-requests/{request_id}")
def erasure_request(request_id: str, user: Applicant) -> dict:
    """S-9 §4: only the applicant who asked; it works after the application is gone."""
    return request_for(request_id, user.id).as_json()


# --- S-4 fit score (docs/design/S-4.md) ------------------------------------------------------


@app.get("/applications/{application_id}")
def application_detail(application_id: str, _user: Recruiter) -> dict:
    """S-4 §4: an application with its fit score and skill lists; recruiter only (R7)."""
    with transaction() as session:
        row = session.get(ApplicationRow, application_id)
        if row is None or row.erasure_requested_at is not None:  # S-9 D6
            raise ApplicationNotFound(application_id)
        return {
            "application_id": row.application_id,
            "posting_id": row.posting_id,
            "applicant_id": row.applicant_id,
            "stage": row.stage,
            "jurisdiction": row.jurisdiction,
            **score_view(session, application_id),
        }


# --- S-8 resume upload (docs/design/S-8.md) ----------------------------------------------------


def get_storage() -> LocalDiskStorage:
    """File storage from settings, read per request (tests point JOBSBOARD_STORAGE_DIR elsewhere)."""
    cfg = storage_settings()
    return LocalDiskStorage(cfg.directory, cfg.max_bytes, cfg.max_file_bytes)


StorageDep = Annotated[LocalDiskStorage, Depends(get_storage)]


def get_mailer() -> Mailer:
    """The alert mailer (S-8 R6); tests override it with a FakeMailer."""
    return build_mailer()


MailerDep = Annotated[Mailer, Depends(get_mailer)]


@app.exception_handler(ApplicationClosed)
def _application_closed(_: Request, exc: ApplicationClosed) -> JSONResponse:
    return JSONResponse(status_code=409, content={"detail": {
        "error": "application_closed", "application_id": exc.application_id}})


@app.exception_handler(TooManyDocuments)
def _too_many_documents(_: Request, exc: TooManyDocuments) -> JSONResponse:
    return JSONResponse(status_code=409, content={"detail": {
        "error": "too_many_documents", "application_id": exc.application_id, "max": exc.maximum}})


@app.exception_handler(FileTooLarge)
def _too_large(_: Request, exc: FileTooLarge) -> JSONResponse:
    return JSONResponse(status_code=413, content={"detail": {"error": "too_large", "max_bytes": exc.max_file_bytes}})


@app.exception_handler(StorageFull)
def _storage_full(_: Request, exc: StorageFull) -> JSONResponse:
    return JSONResponse(status_code=507, content={"detail": {"error": "storage_full"}})


@app.exception_handler(DocumentNotFound)
def _document_not_found(_: Request, exc: DocumentNotFound) -> JSONResponse:
    return JSONResponse(status_code=404, content={"detail": {
        "error": "document_not_found", "document_id": exc.document_id}})


def _visible_application(
    session, application_id: str, user: SignedInUser, *, frozen_ok: bool = False
) -> ApplicationRow:
    """R5: the application's own applicant, or any recruiter; anyone else gets the same 404. An
    application being erased is gone (S-9 D6), unless the caller answers 409 itself (`frozen_ok`)."""
    row = session.get(ApplicationRow, application_id)
    allowed = row is not None and (user.role is Role.RECRUITER or row.applicant_id == user.id)
    if not allowed or (row.erasure_requested_at is not None and not frozen_ok):
        raise ApplicationNotFound(application_id)
    return row


def _not_being_erased(session, application_id: str) -> None:
    """S-9 D6: uploads and stage changes are refused while an erasure request is pending."""
    row = session.get(ApplicationRow, application_id)
    if row is not None and row.erasure_requested_at is not None:
        raise ErasurePending(application_id)


@app.post("/applications/{application_id}/documents", status_code=202, response_model=None)
def upload_document(
    application_id: str,
    user: Applicant,
    storage: StorageDep,
    now: Clock,
    mailer: MailerDep,
    background: BackgroundTasks,
    file: Annotated[UploadFile | None, File()] = None,
) -> dict | JSONResponse:
    """S-8 §4, checks in order: 401/403, 404, 422, 409 closed, 409 too many, 413, 507. Storage
    alerts (R6) are emailed after the response, so they never delay or change it."""
    with transaction() as session:
        row = _visible_application(session, application_id, user, frozen_ok=True)  # applicants: own only (R5)
        _not_being_erased(session, application_id)  # S-9 D6: 409
        if file is None:
            raise RequestValidationError(
                [{"type": "missing", "loc": ("body", "file"), "msg": "Field required", "input": None}]
            )
        if Stage(row.stage) in CLOSED_STAGES:  # S-8; S-10 R8
            raise ApplicationClosed(application_id)
        if document_store.count_for_application(session, application_id) >= MAX_DOCUMENTS:
            raise TooManyDocuments(application_id)

    document_id = uuid.uuid4().hex
    upload_key = f"uploads/{application_id}/{document_id}"
    try:
        stored = storage.put(upload_key, file.file)  # FileTooLarge -> 413 (R1)
    except StorageFull as exc:  # 507, and the "full" alert after the response (R6)
        return JSONResponse(status_code=507, content={"detail": {"error": "storage_full"}},
                            background=BackgroundTask(storage_alerts.on_storage_full, exc.used_bytes,
                                                      exc.max_bytes, mailer=mailer, now=now()))
    with transaction() as session:
        document_store.create_document(
            session, document_id=document_id, application_id=application_id,
            filename=clean_filename(file.filename), declared_content_type=file.content_type,
            upload_key=upload_key, size=stored.size, sha256=stored.sha256, uploaded_at=now(),
        )
    start_workflow("document", document_id, now=now)
    background.add_task(storage_alerts.after_upload, storage.used_bytes(), storage.max_bytes,
                        mailer=mailer, now=now())  # the 80% warning, if due (R6)
    return {"document_id": document_id, "status": "processing"}


@app.get("/applications/{application_id}/documents")
def list_documents(application_id: str, user: CurrentUser) -> dict:
    with transaction() as session:
        _visible_application(session, application_id, user)
        docs = document_store.documents_of(session, application_id)
        latest_runs: dict[str, str] = {}
        for run in session.execute(
            select(WorkflowRunRow).where(WorkflowRunRow.subject_id.in_([d.id for d in docs]))
            .order_by(WorkflowRunRow.seq)
        ).scalars():
            latest_runs[run.subject_id] = run.status
        statuses = {d.id: derive_status(d.scan_status, latest_runs.get(d.id)) for d in docs}
        clean = [d for d in docs if statuses[d.id] == "clean"]
        current = max(clean, key=lambda d: (d.uploaded_at, d.id)).id if clean else None
        return {"documents": [
            {
                "document_id": d.id,
                "filename": d.filename,
                "size": d.size,
                "sha256": d.sha256,
                "status": statuses[d.id],
                "refused_reason": d.refused_reason,
                "refused_message": REFUSAL_MESSAGES.get(d.refused_reason) if d.refused_reason else None,
                "scan_engine_version": d.scan_engine_version,
                "uploaded_at": d.uploaded_at.astimezone(UTC).isoformat(),
                "current": d.id == current,
            }
            for d in docs
        ]}


@app.get("/documents/{document_id}/download")
def download_document(document_id: str, _user: Recruiter, storage: StorageDep) -> Response:
    """S-8 §4: clean files only; any recruiter until Q-12 (D3); one 404 for every other case."""
    with transaction() as session:
        doc = document_store.get_document(session, document_id)
        if doc is None or doc.scan_status != "clean" or not doc.storage_key:
            raise DocumentNotFound(document_id)
        if session.get(ApplicationRow, doc.application_id).erasure_requested_at is not None:  # S-9 D6
            raise DocumentNotFound(document_id)
        key, filename, kind = doc.storage_key, doc.filename, doc.detected_type
    try:
        with storage.open(key) as f:
            content = f.read()
    except ObjectNotFound:
        raise DocumentNotFound(document_id) from None
    ascii_name = filename.encode("ascii", "replace").decode().replace('"', "_").replace("?", "_")
    return Response(
        content=content,
        media_type=CONTENT_TYPES.get(kind or "", "application/octet-stream"),
        headers={
            "Content-Disposition": f"attachment; filename=\"{ascii_name}\"; filename*=UTF-8''{quote(filename)}",
            "X-Content-Type-Options": "nosniff",
        },
    )


# --- the portal (docs/design/portal.md): pages over the same code, added last --------------------

from jobsboard.web import install as install_portal  # noqa: E402  (imports this module's endpoints)

install_portal(app)
