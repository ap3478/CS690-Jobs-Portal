"""Portal pages (docs/design/portal.md §4). Every action calls the same function the matching API
endpoint calls (R1), in process; domain errors are caught here and shown as HTML (§4.1).

Checks run in the order of §4.7: session (redirect to sign-in), CSRF on posts (403), role (403),
existence (404), then the action's own checks in the API's order."""
from __future__ import annotations

import logging
import re
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Annotated, Any
from urllib.parse import urlencode

from fastapi import APIRouter, BackgroundTasks, Depends, FastAPI, Request
from fastapi.exception_handlers import http_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy import func, select
from starlette.concurrency import run_in_threadpool
from starlette.datastructures import FormData, UploadFile
from starlette.exceptions import HTTPException as StarletteHTTPException

from jobsboard import api, settings
from jobsboard.adapters.storage import FileTooLarge
from jobsboard.applications import (
    AlreadyApplied,
    NoticeNotAcknowledged,
    PostingNotOpen,
    applications_of,
    current_notice,
)
from jobsboard.auth.models import OfficeRow, Role, UserRow
from jobsboard.auth.service import create_session, end_session, sign_in
from jobsboard.auth.web import SignedInUser
from jobsboard.db import documents as document_store
from jobsboard.db import postings as posting_store
from jobsboard.db.engine import transaction
from jobsboard.db.models import ApplicationRow
from jobsboard.db.postings import PostingRow
from jobsboard.db.stores import SqlApplicationStore
from jobsboard.documents import MAX_DOCUMENTS, ApplicationClosed, DocumentNotFound, TooManyDocuments
from jobsboard.erasure import ErasurePending
from jobsboard.notifications import notifications_for
from jobsboard.orchestrator.models import RunStatus, WorkflowRunRow
from jobsboard.orchestrator.runner import RunNotFound, RunNotPaused
from jobsboard.orchestrator.workflows import WorkflowKind
from jobsboard.pipeline import CLOSED_STAGES, ApplicationNotFound, InvalidTransition, Stage, allowed_next
from jobsboard.postings import InvalidPosting, OfficeNotFound, PostingNotFound
from jobsboard.settings import storage_settings
from jobsboard.web import security

log = logging.getLogger(__name__)
HERE = Path(__file__).resolve().parent
templates = Jinja2Templates(directory=str(HERE / "templates"))
router = APIRouter(include_in_schema=False)

PRODUCT = "Example Group Jobs"
ROLE_LABELS = {Role.APPLICANT: "Applicant", Role.RECRUITER: "Recruiter", Role.HIRING_MANAGER: "Hiring manager",
               Role.SUPPORT_ADMIN: "Support admin"}
HOMES = {Role.APPLICANT: "/jobs", Role.RECRUITER: "/recruiter", Role.HIRING_MANAGER: "/manager",
         Role.SUPPORT_ADMIN: "/admin/workflows"}
NAV = {
    Role.APPLICANT: [("/jobs", "Jobs"), ("/my/applications", "My applications"), ("/notifications", "Notifications")],
    Role.RECRUITER: [("/recruiter", "Postings"), ("/recruiter/postings/new", "New posting"), ("/jobs", "Jobs"),
                     ("/notifications", "Notifications")],
    Role.HIRING_MANAGER: [("/manager", "Hiring for"), ("/jobs", "Jobs"), ("/notifications", "Notifications")],
    Role.SUPPORT_ADMIN: [("/admin/workflows", "Workflows")],
}

# §4.6: success messages, and the codes each page shows (§4.7 [26]).
DONE = {
    "applied": "Application sent.", "uploaded": "Resume uploaded. It is being checked.",
    "withdrawn": "Application withdrawn.", "erasure_requested": "Your application is being erased.",
    "posting_created": "Posting created.", "moved": "Stage changed.", "manager_set": "Hiring manager updated.",
    "closed": "Posting closed.", "approved": "Approved. Processing continues.",
    "refused": "Refused. Processing stopped.",
    "signed_out": "You have signed out.", "signed_in_again": "Your session ended. Please sign in again.",
}
ERRORS = {
    "invalid_credentials": "Email or password is wrong.",
    "csrf_login": "Your sign-in form expired. Please try again.",
    "too_many_attempts": "Too many attempts. Try again in {minutes}.",
    "notice_not_acknowledged": "Please read the privacy notice and tick the box to apply.",
    "notice_changed": "The privacy notice has changed. Please read it again and tick the box.",
    "already_applied": "You have already applied for this job.",
    "posting_closed": "This job is no longer open.",
    "application_closed": "This application is closed, so no more files can be added.",
    "too_many_documents": "You have uploaded the most files allowed for one application.",
    "too_large": "That file is too large.",
    "no_file": "Choose a file to upload.",
    "storage_full": "Uploads are paused. Please try again later.",
    "invalid_transition": "This application can't move from {from_stage} to {to_stage}.",
    "invalid_stage": "Choose a stage from the list.",
    "erasure_pending": "Erasure has already been requested.",
    "run_not_paused": "This item is no longer waiting for review (it is {run_status}).",
    "invalid_posting": "Please check the form: {field}: {reason}",
    "office_not_found": "Choose an office from the list.",
    "confirm_required": "Tick the box to confirm.",
}
GENERIC_ERROR = "Something went wrong. Please try again."


# --- flow exceptions (handled in install) -------------------------------------------------------


class LoginRequired(Exception):
    def __init__(self, next_path: str | None, *, after_post: bool, stale: bool) -> None:
        self.next_path, self.after_post, self.stale = next_path, after_post, stale


class PageForbidden(Exception):
    pass


class PageNotFound(Exception):
    pass


NOT_FOUND = (ApplicationNotFound, PostingNotFound, RunNotFound, DocumentNotFound)


@contextmanager
def found() -> Iterator[None]:
    try:
        yield
    except NOT_FOUND:
        raise PageNotFound() from None
    except api.Forbidden:
        raise PageForbidden() from None


class PageError(Exception):
    """A domain error to show on the page: the API's status and error code, with message values."""

    def __init__(self, status: int, code: str, label: str | None = None, **values: Any) -> None:
        self.status, self.code, self.label, self.values = status, code, label, values

    @property
    def message(self) -> str:
        text = ERRORS.get(self.code, GENERIC_ERROR)
        try:
            text = text.format(**self.values)
        except (KeyError, IndexError):
            text = ERRORS.get(self.code, GENERIC_ERROR)
        return f"{self.label}: {text}" if self.label else text


def page_error(exc: Exception, *, label: str | None = None, applicant_view: bool = False) -> PageError:
    """Map a domain exception to the API's status and code (the same as api.py's handlers)."""
    if isinstance(exc, NOT_FOUND):
        raise PageNotFound() from None
    if isinstance(exc, InvalidTransition):
        name = (lambda s: settings.APPLICANT_STAGE_LABELS[s.value]) if applicant_view else (lambda s: s.value)
        return PageError(409, "invalid_transition", label, from_stage=name(exc.from_stage), to_stage=name(exc.to_stage))
    if isinstance(exc, RunNotPaused):
        return PageError(409, "run_not_paused", label, run_status=exc.status.replace("_", " ").capitalize())
    if isinstance(exc, InvalidPosting):
        return PageError(422, "invalid_posting", label, field=exc.field.replace("_", " "), reason=exc.reason)
    simple = {AlreadyApplied: (409, "already_applied"), PostingNotOpen: (409, "posting_closed"),
              ApplicationClosed: (409, "application_closed"), TooManyDocuments: (409, "too_many_documents"),
              FileTooLarge: (413, "too_large"), ErasurePending: (409, "erasure_pending"),
              OfficeNotFound: (404, "office_not_found"), RequestValidationError: (422, "no_file")}
    for cls, (status, code) in simple.items():
        if isinstance(exc, cls):
            return PageError(status, code, label)
    raise exc


DOMAIN_ERRORS = (InvalidTransition, RunNotPaused, InvalidPosting, AlreadyApplied, PostingNotOpen, ApplicationClosed,
                 TooManyDocuments, FileTooLarge, ErasurePending, OfficeNotFound, RequestValidationError, *NOT_FOUND)


# --- dependencies -------------------------------------------------------------------------------


_POST_PAGES = [
    (re.compile(r"^/jobs/([^/]+)/apply$"), "/jobs/{0}"),
    (re.compile(r"^/my/applications/([^/]+)/[^/]+$"), "/my/applications/{0}"),
    (re.compile(r"^/recruiter/postings/new$"), "/recruiter/postings/new"),
    (re.compile(r"^/recruiter/postings/([^/]+)/[^/]+$"), "/recruiter/postings/{0}"),
]


def _next_for(request: Request, form: FormData | None) -> str | None:
    path = request.url.path
    if request.method == "GET":
        return security.safe_next(path + (f"?{request.url.query}" if request.url.query else ""))
    for pattern, page in _POST_PAGES:
        if m := pattern.match(path):
            return page.format(*m.groups())
    m = re.match(r"^/recruiter/applications/([^/]+)/stage$", path)
    if m and form is not None and form.get("back") == "application":
        return f"/recruiter/applications/{m.group(1)}"
    return "/recruiter" if path.startswith("/recruiter") else None


async def form_of(request: Request) -> FormData:
    return await request.form()


async def page_user(request: Request) -> SignedInUser:
    user = await run_in_threadpool(security.signed_in_user, request)
    if user is None:
        form = await request.form() if request.method == "POST" else None
        raise LoginRequired(_next_for(request, form), after_post=request.method == "POST",
                            stale=security.session_token(request) is not None)
    return user


async def checked_form(request: Request, user: Annotated[SignedInUser, Depends(page_user)]) -> FormData:
    """R4: every post carries this session's CSRF token, or nothing changes (403)."""
    form = await request.form()
    if not security.csrf_ok(request, form.get("csrf_token")):
        raise PageForbidden()
    return form


User = Annotated[SignedInUser, Depends(page_user)]
Form = Annotated[FormData, Depends(checked_form)]


def need(user: SignedInUser, *roles: Role) -> None:
    if user.role not in roles:
        raise PageForbidden()


def field(form: FormData, name: str) -> str:
    value = form.get(name)
    return value if isinstance(value, str) else ""


def confirmed(form: FormData, name: str = "confirm") -> bool:
    return field(form, name) == "yes"


def see_other(url: str, done: str | None = None) -> RedirectResponse:
    return RedirectResponse(url + (f"?{urlencode({'done': done})}" if done else ""), status_code=303)


# --- rendering ----------------------------------------------------------------------------------


def _when(value: Any) -> str:
    if value is None or value == "":
        return ""
    if isinstance(value, str):
        value = datetime.fromisoformat(value)
    if value.tzinfo is None:
        value = value.replace(tzinfo=UTC)
    return value.astimezone(UTC).strftime("%Y-%m-%d %H:%M UTC")


def _size(n: int) -> str:
    return f"{n / 1024:.1f} KB" if n < 1024 * 1024 else f"{n / (1024 * 1024):.1f} MB"


def _cap(value: Any) -> str:
    return str(value or "").replace("_", " ").capitalize()


templates.env.filters.update(when=_when, size=_size, cap=_cap)
templates.env.globals.update(product=PRODUCT)


def render(request: Request, user: SignedInUser | None, template: str, *, status: int = 200,
           done: tuple[str, ...] = (), error: PageError | str | None = None, background: Any = None,
           **context: Any) -> Response:
    code = request.query_params.get("done")
    token = security.session_token(request)
    message = error.message if isinstance(error, PageError) else error
    return templates.TemplateResponse(request, template, {
        "user": user, "role_label": ROLE_LABELS.get(user.role) if user else None,
        "nav": NAV.get(user.role, []) if user else [], "csrf": security.csrf_for_session(token) if token else "",
        "done_message": DONE[code] if code in done and code in DONE else None, "error": message,
        "Stage": Stage, "labels": settings.APPLICANT_STAGE_LABELS, **context,
    }, status_code=status, background=background)


def message_page(request: Request, status: int) -> Response:
    user = security.signed_in_user(request)
    title, text = {403: ("Not allowed", "You don't have access to this page."),
                   404: ("Not found", "We couldn't find that page."),
                   405: ("Not allowed", "That action isn't available here.")}[status]
    return render(request, user, "message.html", status=status, title=title, text=text)


def _names(s: Any, application_ids: list[str]) -> dict[str, str]:
    """D4: applicants' display names (falling back to email) by application id."""
    if not application_ids:
        return {}
    rows = s.execute(select(ApplicationRow.application_id, UserRow.display_name, UserRow.email)
                     .join(UserRow, UserRow.id == ApplicationRow.applicant_id)
                     .where(ApplicationRow.application_id.in_(application_ids))).all()
    return {a: (n or e) for a, n, e in rows}


def _with_manager_email(s: Any, posting: dict[str, Any]) -> dict[str, Any]:
    """Recruiter pages show the hiring manager's email and prefill it in the form; S-11's posting view
    gives only the name and id, so the email is read here (recruiters only, as the view is)."""
    manager = posting.get("hiring_manager")
    if manager:
        user = s.get(UserRow, manager["user_id"])
        posting = {**posting, "hiring_manager": {**manager, "email": user.email if user else ""}}
    return posting


def _options(stage: str) -> list[str]:
    nxt = allowed_next(Stage(stage))
    return [s.value for s in Stage if s in nxt]


# --- sign-in ------------------------------------------------------------------------------------


def _set_session(response: Response, token: str) -> None:
    response.set_cookie(settings.SESSION_COOKIE_NAME, token, max_age=settings.SESSION_HOURS * 3600, httponly=True,
                        samesite="lax", secure=settings.session_cookie_secure(), path="/")


def _login_page(request: Request, *, status: int = 200, error: str | None = None, email: str = "",
                next_path: str | None = None, retry_after: int | None = None) -> Response:
    token = security.login_csrf(request)
    message = None
    if error == "too_many_attempts":
        minutes = -(-retry_after // 60)
        message = ERRORS[error].format(minutes="1 minute" if minutes == 1 else f"{minutes} minutes")
    elif error:
        message = ERRORS[error]
    resp = render(request, None, "login.html", status=status, done=("signed_out", "signed_in_again"),
                  error=message, login_csrf=token, email=email, next_path=next_path)
    if retry_after is not None:
        resp.headers["Retry-After"] = str(retry_after)
    resp.set_cookie(security.LOGIN_CSRF_COOKIE, token, max_age=security.LOGIN_CSRF_SECONDS, httponly=True,
                    samesite="strict", secure=settings.session_cookie_secure(), path="/login")
    return resp


@router.get("/")
def home(request: Request) -> Response:
    user = security.signed_in_user(request)
    resp = see_other(HOMES[user.role] if user else "/login")
    if user is None and security.session_token(request):
        resp.delete_cookie(settings.SESSION_COOKIE_NAME, path="/")
    return resp


@router.get("/login")
def login_form(request: Request, next: str | None = None) -> Response:  # noqa: A002
    user = security.signed_in_user(request)
    if user is not None:
        return see_other(HOMES[user.role])
    resp = _login_page(request, next_path=security.safe_next(next))
    if security.session_token(request):
        resp.delete_cookie(settings.SESSION_COOKIE_NAME, path="/")
    return resp


@router.post("/login")
def login(request: Request, form: Annotated[FormData, Depends(form_of)]) -> Response:
    email, password = field(form, "email"), field(form, "password")
    next_path = security.safe_next(field(form, "next"))
    if not security.login_csrf_ok(request, form.get("csrf_token")):
        return _login_page(request, status=403, error="csrf_login", email=email, next_path=next_path)
    if not email.strip() or not password.strip():  # §4.7: empty fields are not checked or counted
        return _login_page(request, status=401, error="invalid_credentials", email=email, next_path=next_path)
    with transaction() as s:  # the count commits; refusals are answered after (login-limit.md §4.1)
        result = sign_in(s, email, password)
        token = create_session(s, result.user) if result.user is not None else None
        role = Role(result.user.role) if result.user is not None else None
    if result.locked_for_seconds is not None:
        return _login_page(request, status=429, error="too_many_attempts", email=email, next_path=next_path,
                           retry_after=result.locked_for_seconds)
    if token is None:
        return _login_page(request, status=401, error="invalid_credentials", email=email, next_path=next_path)
    resp = see_other(next_path or HOMES[role])
    _set_session(resp, token)
    resp.delete_cookie(security.LOGIN_CSRF_COOKIE, path="/login")
    return resp


@router.post("/logout")
def logout(request: Request, form: Annotated[FormData, Depends(form_of)]) -> Response:
    token = security.session_token(request)
    if token and security.signed_in_user(request) is not None:
        if not security.csrf_ok(request, form.get("csrf_token")):
            raise PageForbidden()
        with transaction() as s:
            end_session(s, token)
    resp = see_other("/login", "signed_out")
    resp.delete_cookie(settings.SESSION_COOKIE_NAME, path="/")
    return resp


# --- everyone -----------------------------------------------------------------------------------


@router.get("/jobs")
def jobs(request: Request, user: User) -> Response:
    with transaction() as s:
        postings = posting_store.list_open(s)
    return render(request, user, "jobs.html", postings=postings)


def _posting_page(request: Request, user: SignedInUser, posting_id: str, *, status: int = 200,
                  error: PageError | None = None) -> Response:
    with transaction() as s, found():
        posting = posting_store.get_posting(s, posting_id, with_manager=user.role is Role.RECRUITER)
        posting = _with_manager_email(s, posting)
        row = s.get(PostingRow, posting_id)
        is_manager = user.role is Role.HIRING_MANAGER and row.hiring_manager_id == user.id
        mine = notice = None
        erasing = False
        if user.role is Role.APPLICANT:
            app = s.execute(select(ApplicationRow).where(ApplicationRow.posting_id == posting_id,
                                                         ApplicationRow.applicant_id == user.id)).scalar_one_or_none()
            if app is not None and app.erasure_requested_at is None:
                mine = {"application_id": app.application_id, "applied_at": app.applied_at}
            erasing = app is not None and app.erasure_requested_at is not None
            if app is None and row.status == "open":
                notice = current_notice(s, row, user.id)
    paragraphs = [line.strip() for line in notice.text.splitlines()] if notice else []  # one per line (S-17)
    return render(request, user, "posting.html", status=status, error=error, posting=posting, mine=mine,
                  erasing=erasing, notice=notice, paragraphs=[p for p in paragraphs if p], is_manager=is_manager)


@router.get("/jobs/{posting_id}")
def posting_page(request: Request, posting_id: str, user: User) -> Response:
    return _posting_page(request, user, posting_id)


@router.post("/jobs/{posting_id}/apply")
def apply(request: Request, posting_id: str, user: User, form: Form, now: api.Clock) -> Response:
    need(user, Role.APPLICANT)
    ticked = field(form, "notice_acknowledged") == "yes"
    version = field(form, "notice_version") or None
    try:
        made = api.apply(posting_id=posting_id, user=user, now=now,
                         body={"notice_acknowledged": ticked, "notice_version": version})
    except NoticeNotAcknowledged:
        err = PageError(422, "notice_changed" if ticked else "notice_not_acknowledged")
        return _posting_page(request, user, posting_id, status=422, error=err)
    except DOMAIN_ERRORS as exc:
        err = page_error(exc)
        return _posting_page(request, user, posting_id, status=err.status, error=err)
    return see_other(f"/my/applications/{made['application_id']}", "applied")


@router.get("/notifications")
def notifications(request: Request, user: User) -> Response:
    with transaction() as s:
        notes = notifications_for(s, user.id)
    return render(request, user, "notifications.html", notifications=notes)


# --- applicant ----------------------------------------------------------------------------------


@router.get("/my/applications")
def my_applications(request: Request, user: User) -> Response:
    need(user, Role.APPLICANT)
    with transaction() as s:
        mine = [a.as_json() for a in applications_of(s, user.id)]
    return render(request, user, "my_applications.html", done=("erasure_requested",), applications=mine)


def _own_application(user: SignedInUser, application_id: str) -> ApplicationRow:
    with transaction() as s:
        row = s.get(ApplicationRow, application_id)
        if row is None or row.applicant_id != user.id or row.erasure_requested_at is not None:
            raise PageNotFound()
        s.expunge(row)
    return row


def _my_application_page(request: Request, user: SignedInUser, application_id: str, *, status: int = 200,
                         error: PageError | None = None, background: Any = None) -> Response:
    row = _own_application(user, application_id)
    with transaction() as s:
        entry = next(a.as_json() for a in applications_of(s, user.id) if a.application_id == application_id)
    with found():
        documents = api.list_documents(application_id, user)["documents"]
    stage = Stage(row.stage)
    closed = stage in CLOSED_STAGES
    return render(request, user, "my_application.html", status=status, error=error, background=background,
                  done=("applied", "uploaded", "withdrawn"), application=entry, documents=documents,
                  can_upload=not closed and len(documents) < MAX_DOCUMENTS, closed=closed,
                  full=len(documents) >= MAX_DOCUMENTS, max_documents=MAX_DOCUMENTS,
                  max_mb=storage_settings().max_file_bytes // (1024 * 1024),
                  can_withdraw=Stage.WITHDRAWN in allowed_next(stage))


@router.get("/my/applications/{application_id}")
def my_application(request: Request, application_id: str, user: User) -> Response:
    need(user, Role.APPLICANT)
    return _my_application_page(request, user, application_id)


@router.post("/my/applications/{application_id}/documents")
def upload(request: Request, application_id: str, user: User, form: Form, storage: api.StorageDep,
           now: api.Clock, mailer: api.MailerDep, background: BackgroundTasks) -> Response:
    need(user, Role.APPLICANT)
    _own_application(user, application_id)
    file = form.get("file")
    chosen = file if isinstance(file, UploadFile) and file.filename else None
    try:
        result = api.upload_document(application_id=application_id, user=user, storage=storage, now=now,
                                     mailer=mailer, background=background, file=chosen)
    except DOMAIN_ERRORS as exc:
        err = page_error(exc, label="Upload a resume")
        return _my_application_page(request, user, application_id, status=err.status, error=err)
    if isinstance(result, JSONResponse):  # 507 storage_full, with its alert to send afterwards
        err = PageError(result.status_code, "storage_full", "Upload a resume")
        return _my_application_page(request, user, application_id, status=err.status, error=err,
                                    background=result.background)
    return see_other(f"/my/applications/{application_id}", "uploaded")


@router.post("/my/applications/{application_id}/withdraw")
def withdraw(request: Request, application_id: str, user: User, form: Form) -> Response:
    need(user, Role.APPLICANT)
    _own_application(user, application_id)
    if not confirmed(form):
        err = PageError(422, "confirm_required", "Withdraw")
        return _my_application_page(request, user, application_id, status=422, error=err)
    try:
        with transaction() as s:
            api.withdraw_application(application_id, SqlApplicationStore(s), user)
    except DOMAIN_ERRORS as exc:
        err = page_error(exc, label="Withdraw", applicant_view=True)
        return _my_application_page(request, user, application_id, status=err.status, error=err)
    return see_other(f"/my/applications/{application_id}", "withdrawn")


@router.post("/my/applications/{application_id}/erase")
def erase(request: Request, application_id: str, user: User, form: Form, now: api.Clock) -> Response:
    need(user, Role.APPLICANT)
    _own_application(user, application_id)
    if not confirmed(form):
        err = PageError(422, "confirm_required", "Delete my application data")
        return _my_application_page(request, user, application_id, status=422, error=err)
    try:
        api.request_application_erasure(application_id, user, now)
    except DOMAIN_ERRORS as exc:
        err = page_error(exc, label="Delete my application data")
        return _my_application_page(request, user, application_id, status=err.status, error=err)
    return see_other("/my/applications", "erasure_requested")


# --- recruiter ----------------------------------------------------------------------------------


@router.get("/recruiter")
def recruiter_home(request: Request, user: User) -> Response:
    need(user, Role.RECRUITER)
    with transaction() as s:
        postings = posting_store.all_postings(s)
        counts: dict[str, dict[str, int]] = {}
        for posting_id, stage, n in s.execute(
            select(ApplicationRow.posting_id, ApplicationRow.stage, func.count())
            .where(ApplicationRow.erasure_requested_at.is_(None))
            .group_by(ApplicationRow.posting_id, ApplicationRow.stage)
        ).all():
            counts.setdefault(posting_id, {})[stage] = n
    return render(request, user, "recruiter_home.html", postings=postings, counts=counts)


def _new_posting_page(request: Request, user: SignedInUser, *, status: int = 200, error: PageError | None = None,
                      values: dict[str, str] | None = None) -> Response:
    with transaction() as s:
        offices = [(o.id, o.name) for o in s.execute(select(OfficeRow).order_by(OfficeRow.name)).scalars()]
    return render(request, user, "posting_new.html", status=status, error=error, offices=offices, values=values or {})


@router.get("/recruiter/postings/new")
def new_posting_form(request: Request, user: User) -> Response:
    need(user, Role.RECRUITER)
    return _new_posting_page(request, user)


def _skills(text: str) -> list[str]:
    return [part for part in text.split(",") if part.strip()]  # §4.7: blank pieces dropped; S-6 does the rest


@router.post("/recruiter/postings/new")
def new_posting(request: Request, user: User, form: Form, now: api.Clock) -> Response:
    need(user, Role.RECRUITER)
    names = ("title", "description", "level", "location", "office_id", "required_skills", "preferred_skills",
             "hiring_manager_email")
    values = {n: field(form, n) for n in names}
    try:
        body = api.PostingBody(
            title=values["title"], description=values["description"], level=values["level"],
            location=values["location"], office_id=values["office_id"],
            required_skills=_skills(values["required_skills"]), preferred_skills=_skills(values["preferred_skills"]),
            hiring_manager_email=values["hiring_manager_email"].strip() or None)
        made = api.create_posting(body, user, now)
    except DOMAIN_ERRORS as exc:
        err = page_error(exc)
        return _new_posting_page(request, user, status=err.status, error=err, values=values)
    return see_other(f"/recruiter/postings/{made['posting_id']}", "posting_created")


def _recruiter_posting_page(request: Request, user: SignedInUser, posting_id: str, *, status: int = 200,
                            error: PageError | None = None) -> Response:
    with found():
        with transaction() as s:
            posting = _with_manager_email(s, posting_store.get_posting(s, posting_id, with_manager=True))
        ranked = api.ranked(posting_id, user)
        with transaction() as s:
            stages = api.pipeline(posting_id, SqlApplicationStore(s), user)["stages"]
            names = _names(s, [a for ids in stages.values() for a in ids])
    stage_of = {a: stage for stage, ids in stages.items() for a in ids}
    return render(request, user, "recruiter_posting.html", status=status, error=error,
                  done=("posting_created", "moved", "manager_set", "closed"), posting=posting, ranked=ranked,
                  stages=stages, names=names, options={a: _options(st) for a, st in stage_of.items()})


@router.get("/recruiter/postings/{posting_id}")
def recruiter_posting(request: Request, posting_id: str, user: User) -> Response:
    need(user, Role.RECRUITER)
    return _recruiter_posting_page(request, user, posting_id)


@router.post("/recruiter/postings/{posting_id}/hiring-manager")
def set_manager(request: Request, posting_id: str, user: User, form: Form) -> Response:
    need(user, Role.RECRUITER)
    email = field(form, "hiring_manager_email").strip() or None
    try:
        api.assign_hiring_manager(posting_id, api.HiringManagerBody(hiring_manager_email=email), user)
    except DOMAIN_ERRORS as exc:
        err = page_error(exc, label="Hiring manager")
        if err.code == "invalid_posting":
            err = PageError(422, "invalid_posting", None, field="Hiring manager", reason=exc.reason)
        return _recruiter_posting_page(request, user, posting_id, status=err.status, error=err)
    return see_other(f"/recruiter/postings/{posting_id}", "manager_set")


@router.post("/recruiter/postings/{posting_id}/close")
def close(request: Request, posting_id: str, user: User, form: Form, now: api.Clock) -> Response:
    need(user, Role.RECRUITER)
    with transaction() as s, found():
        posting_store.get_posting(s, posting_id)
    if not confirmed(form):
        err = PageError(422, "confirm_required", "Close posting")
        return _recruiter_posting_page(request, user, posting_id, status=422, error=err)
    with found():
        api.close_posting(posting_id, user, now)
    return see_other(f"/recruiter/postings/{posting_id}", "closed")


@router.post("/recruiter/applications/{application_id}/stage")
def move(request: Request, application_id: str, user: User, form: Form) -> Response:
    need(user, Role.RECRUITER)
    with transaction() as s:
        row = s.get(ApplicationRow, application_id)
        if row is None:
            raise PageNotFound()
        posting_id = row.posting_id
    to_application = field(form, "back") == "application"

    def back(status: int, err: PageError) -> Response:
        if to_application:
            return _recruiter_application_page(request, user, application_id, status=status, error=err)
        return _recruiter_posting_page(request, user, posting_id, status=status, error=err)

    try:
        stage = Stage(field(form, "to_stage"))
    except ValueError:
        return back(422, PageError(422, "invalid_stage", "Move stage"))
    try:
        with transaction() as s:
            api.change_stage(application_id, api.MoveStageBody(to_stage=stage), SqlApplicationStore(s), user)
    except DOMAIN_ERRORS as exc:
        err = page_error(exc, label="Move stage")
        return back(err.status, err)
    if to_application:
        return see_other(f"/recruiter/applications/{application_id}", "moved")
    return see_other(f"/recruiter/postings/{posting_id}", "moved")


def _recruiter_application_page(request: Request, user: SignedInUser, application_id: str, *, status: int = 200,
                                error: PageError | None = None) -> Response:
    with found():
        detail = api.application_detail(application_id, user)
        documents = api.list_documents(application_id, user)["documents"]
        runs = api.workflow(application_id, user)["runs"]
    with transaction() as s:
        name = _names(s, [application_id]).get(application_id, "")
        posting = posting_store.get_posting(s, detail["posting_id"])
        reviewer_ids = {st["reviewed_by"] for r in runs for st in r["steps"] if st["reviewed_by"]}
        reviewers = {u.id: (u.display_name or u.email) for u in
                     s.execute(select(UserRow).where(UserRow.id.in_(reviewer_ids))).scalars()} if reviewer_ids else {}
    return render(request, user, "recruiter_application.html", status=status, error=error,
                  done=("moved", "approved", "refused"), detail=detail, name=name, posting=posting,
                  documents=documents, runs=runs, reviewers=reviewers, options=_options(detail["stage"]))


@router.get("/recruiter/applications/{application_id}")
def recruiter_application(request: Request, application_id: str, user: User) -> Response:
    need(user, Role.RECRUITER)
    return _recruiter_application_page(request, user, application_id)


def _application_of_run(run_id: str) -> str | None:
    with transaction() as s:
        run = s.get(WorkflowRunRow, run_id)
        if run is None:
            raise PageNotFound()
        doc = document_store.get_document(s, run.subject_id)
        if doc is not None:
            return doc.application_id
        return run.subject_id if s.get(ApplicationRow, run.subject_id) is not None else None


def _review(request: Request, run_id: str, user: SignedInUser, approve: bool) -> Response:
    need(user, Role.RECRUITER)
    application_id = _application_of_run(run_id)
    try:
        (api.approve_run if approve else api.refuse_run)(run_id, user)
    except DOMAIN_ERRORS as exc:
        err = page_error(exc, label="Review")
        if application_id is None:
            return render(request, user, "message.html", status=err.status, title="Review", text=err.message)
        return _recruiter_application_page(request, user, application_id, status=err.status, error=err)
    done = "approved" if approve else "refused"
    return see_other(f"/recruiter/applications/{application_id}" if application_id else "/recruiter", done)


@router.post("/recruiter/workflow-runs/{run_id}/approve")
def approve(request: Request, run_id: str, user: User, form: Form) -> Response:
    return _review(request, run_id, user, approve=True)


@router.post("/recruiter/workflow-runs/{run_id}/refuse")
def refuse(request: Request, run_id: str, user: User, form: Form) -> Response:
    return _review(request, run_id, user, approve=False)


# --- hiring manager -----------------------------------------------------------------------------


@router.get("/manager")
def manager_home(request: Request, user: User) -> Response:
    need(user, Role.HIRING_MANAGER)
    with transaction() as s:
        postings = posting_store.postings_managed_by(s, user.id)
    return render(request, user, "manager_home.html", postings=postings)


@router.get("/manager/postings/{posting_id}/compare")
def compare(request: Request, posting_id: str, user: User) -> Response:
    need(user, Role.RECRUITER, Role.HIRING_MANAGER)
    with found():
        view = api.posting_comparison(posting_id, user)
        with transaction() as s:
            posting = posting_store.get_posting(s, posting_id)
    return render(request, user, "compare.html", view=view, posting=posting)


# --- wiring -------------------------------------------------------------------------------------


def install(app: FastAPI) -> None:
    """Add the portal to the API app: routes, /static, HTML for portal paths, and headers (§4.3)."""
    app.include_router(router)
    app.mount("/static", StaticFiles(directory=str(HERE / "static")), name="static")

    @app.exception_handler(LoginRequired)
    def _login_required(request: Request, exc: LoginRequired) -> Response:
        query = {}
        if exc.next_path:
            query["next"] = exc.next_path
        if exc.after_post:
            query["done"] = "signed_in_again"
        resp = RedirectResponse("/login" + (f"?{urlencode(query)}" if query else ""), status_code=303)
        if exc.stale:
            resp.delete_cookie(settings.SESSION_COOKIE_NAME, path="/")
        return resp

    @app.exception_handler(PageForbidden)
    def _forbidden(request: Request, _: PageForbidden) -> Response:
        return message_page(request, 403)

    @app.exception_handler(PageNotFound)
    def _not_found(request: Request, _: PageNotFound) -> Response:
        return message_page(request, 404)

    @app.exception_handler(StarletteHTTPException)
    async def _http(request: Request, exc: StarletteHTTPException) -> Response:
        if security.is_portal_path(request.url.path) and exc.status_code in (404, 405):
            return await run_in_threadpool(message_page, request, exc.status_code)
        return await http_exception_handler(request, exc)

    @app.middleware("http")
    async def _portal_headers(request: Request, call_next: Any) -> Response:
        response = await call_next(request)
        path = request.url.path
        if security.is_portal_path(path):
            response.headers.update(security.PAGE_HEADERS)
            static = path.startswith("/static/") and response.status_code == 200
            response.headers["Cache-Control"] = "public, max-age=3600" if static else "no-store"
        return response


# --- support admin (docs/backend-design.md §3.4) -----------------------------------------------

# E8's step states: the label always written next to the colour, and the colour's CSS class.
STEP_STATES = {
    "passed": ("Passed", "ok"), "approved": ("Approved", "ok"), "retrying": ("Retrying", "warn"),
    "needs_review": ("Needs review", "warn"), "queued": ("Queued", "info"), "failed": ("Failed", "bad"),
    "rejected": ("Rejected", "bad"), "refused": ("Refused", "bad"), "not_reached": ("Not reached", "idle"),
}
# E9's statuses (agents and dependencies): label and colour class.
HEALTH_STATES = {
    "healthy": ("Healthy", "ok"), "up": ("Up", "ok"), "degraded": ("Degraded", "warn"), "down": ("Down", "bad"),
    "idle": ("Idle", "idle"), "not_configured": ("Not configured", "idle"),
}
RUN_TONES = {"running": "info", "paused": "warn", "done": "ok", "failed": "bad", "rejected": "bad",
             "cancelled": "idle"}
WINDOWS = {"1h": timedelta(hours=1), "24h": timedelta(hours=24), "7d": timedelta(days=7), "all": None}


def _ms_text(ms: int | None) -> str:
    if ms is None:
        return ""
    if ms < 1000:
        return f"{ms} ms"
    return f"{ms / 1000:.1f} s" if ms < 60_000 else f"{ms / 60_000:.1f} min"


templates.env.filters.update(ms=_ms_text)


def _choice(value: str | None, enum: type[WorkflowKind] | type[RunStatus]) -> Any:
    try:
        return enum(value) if value else None
    except ValueError:
        return None


@router.get("/admin/workflows")
def admin_workflows(request: Request, user: User, now: api.Clock,
                    ping: Annotated[Callable[[], None], Depends(api.get_scanner_ping)],
                    workflow: str | None = None, status: str | None = None, window: str = "24h") -> Response:
    """The support admin's observability pane: E8 drawn as tiles and a colour-coded step strip.
    A filter value the API would refuse is dropped here, so the page always answers."""
    need(user, Role.SUPPORT_ADMIN)
    window = window if window in WINDOWS else "24h"
    span = WINDOWS[window]
    view = api.admin_workflow_runs(user, workflow=_choice(workflow, WorkflowKind), status=_choice(status, RunStatus),
                                   since=datetime.now(UTC) - span if span else None, limit=50)
    health = api.admin_health(user, now, ping)
    return render(request, user, "admin_workflows.html", view=view, health=health, health_states=HEALTH_STATES,
                  states=STEP_STATES, run_tones=RUN_TONES,
                  workflows=[w.value for w in WorkflowKind], statuses=[s.value for s in RunStatus],
                  windows=list(WINDOWS), chosen={"workflow": workflow or "", "status": status or "", "window": window})
