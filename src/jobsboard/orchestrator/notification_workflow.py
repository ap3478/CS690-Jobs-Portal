"""The notification workflow (AG-8 §4): one step, Herald; subject: the notification event id.
Importing this module registers the workflow; the API and the worker import it."""
from __future__ import annotations

from sqlalchemy.orm import Session

from jobsboard.agents.notification import NotificationAgent, NotificationInput
from jobsboard.notifications import NotificationEventRow
from jobsboard.orchestrator.workflows import Step, StepOutputs, Workflow, WorkflowKind, register


def _event_exists(s: Session, subject_id: str) -> bool:
    return s.get(NotificationEventRow, subject_id) is not None


def _notification_input(subject_id: str, outputs: StepOutputs) -> NotificationInput:
    return NotificationInput(event_id=subject_id)


NOTIFICATION_WORKFLOW = register(Workflow(
    name=WorkflowKind.NOTIFICATION.value,
    steps=(Step("notification", NotificationAgent(), _notification_input),),
    subject_exists=_event_exists,
))
