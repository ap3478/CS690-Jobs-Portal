"""The erasure workflow (AG-9 §4): one step, Sweeper; subject: the erasure request id. Importing
this module registers the workflow; the API and the worker import it."""
from __future__ import annotations

from sqlalchemy.orm import Session

from jobsboard.agents.erasure import ErasureAgent, ErasureInput
from jobsboard.db.erasure import ErasureRequestRow
from jobsboard.orchestrator.workflows import Step, StepOutputs, Workflow, WorkflowKind, register


def _request_exists(s: Session, subject_id: str) -> bool:
    return s.get(ErasureRequestRow, subject_id) is not None


def _erasure_input(subject_id: str, outputs: StepOutputs) -> ErasureInput:
    return ErasureInput(request_id=subject_id)


ERASURE_WORKFLOW = register(Workflow(
    name=WorkflowKind.ERASURE.value,
    steps=(Step("erasure", ErasureAgent(), _erasure_input),),
    subject_exists=_request_exists,
))
