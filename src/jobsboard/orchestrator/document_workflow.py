"""The document workflow (S-8 D5; architecture.md §4.2): one run per uploaded document, whose
subject is the document id. Built so far: Porter, Sentinel, Scribe, Warden, Scout, Gauge, Narrator.
Importing this module registers the workflow; the API and the worker import it."""
from __future__ import annotations

from jobsboard.agents.compliance import ComplianceAgent, ComplianceInput
from jobsboard.agents.explanation import ExplanationAgent, ExplanationInput
from jobsboard.agents.extraction import ExtractionAgent
from jobsboard.agents.intake import IntakeAgent, IntakeInput, StoredFile
from jobsboard.agents.scoring import ScoringAgent, ScoringInput
from jobsboard.agents.security_scan import ScanResult, SecurityScanAgent
from jobsboard.agents.skill_extraction import SkillExtractionAgent, SkillInput
from jobsboard.db.documents import document_exists
from jobsboard.orchestrator.workflows import Step, StepOutputs, Workflow, WorkflowKind, register


def _intake_input(subject_id: str, outputs: StepOutputs) -> IntakeInput:
    return IntakeInput(document_id=subject_id)


def _scan_input(subject_id: str, outputs: StepOutputs) -> StoredFile:
    return StoredFile(**outputs["intake"])


def _extraction_input(subject_id: str, outputs: StepOutputs) -> ScanResult:
    return ScanResult(**outputs["security_scan"])


def _compliance_input(subject_id: str, outputs: StepOutputs) -> ComplianceInput:
    return ComplianceInput(document_id=subject_id, application_id=outputs["security_scan"]["application_id"],
                           text=outputs["extraction"]["text"])


def _skill_input(subject_id: str, outputs: StepOutputs) -> SkillInput:
    compliance = outputs["compliance"]
    return SkillInput(document_id=subject_id, application_id=compliance["application_id"],
                      redacted_text=compliance["redacted_text"], llm_allowed=compliance["llm_allowed"])


def _scoring_input(subject_id: str, outputs: StepOutputs) -> ScoringInput:
    found = outputs["skill_extraction"]
    return ScoringInput(document_id=subject_id, application_id=found["application_id"], current=found["current"],
                        skills=[skill["name"] for skill in found["skills"]])


def _explanation_input(subject_id: str, outputs: StepOutputs) -> ExplanationInput:
    scored = outputs["scoring"]
    return ExplanationInput(
        application_id=scored["application_id"], document_id=subject_id, scored=scored["scored"],
        matched_required=scored["matched_required"], missing_required=scored["missing_required"],
        matched_preferred=scored["matched_preferred"], missing_preferred=scored["missing_preferred"])


DOCUMENT_WORKFLOW = register(Workflow(
    name=WorkflowKind.DOCUMENT.value,
    steps=(
        Step("intake", IntakeAgent(), _intake_input),
        Step("security_scan", SecurityScanAgent(), _scan_input),
        Step("extraction", ExtractionAgent(), _extraction_input),
        Step("compliance", ComplianceAgent(), _compliance_input),
        Step("skill_extraction", SkillExtractionAgent(), _skill_input),
        Step("scoring", ScoringAgent(), _scoring_input),
        Step("explanation", ExplanationAgent(), _explanation_input),
    ),
    subject_exists=document_exists,
))
