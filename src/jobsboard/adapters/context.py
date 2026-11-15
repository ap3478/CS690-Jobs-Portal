"""Build the AgentContext: real services for the worker, fakes for tests."""
from __future__ import annotations

from pathlib import Path

from jobsboard.adapters.clamav import ClamdScanner, FakeScanner, Scanner
from jobsboard.adapters.llm import LLMClient
from jobsboard.adapters.storage import LocalDiskStorage
from jobsboard.agents.base import AgentContext
from jobsboard.settings import (
    DEFAULT_STORAGE_MAX_BYTES,
    clamd_settings,
    max_upload_bytes,
    storage_settings,
)


def build_context() -> AgentContext:
    """The worker's services, from settings. No LLM until a provider is approved (Q-13)."""
    store = storage_settings()
    clam = clamd_settings()
    return AgentContext(
        storage=LocalDiskStorage(store.directory, store.max_bytes, store.max_file_bytes),
        scanner=ClamdScanner(clam.host, clam.port, clam.timeout_seconds),
        llm=None,
    )


def fake_context(
    storage_dir: Path,
    *,
    scanner: Scanner | None = None,
    llm: LLMClient | None = None,
    max_bytes: int = DEFAULT_STORAGE_MAX_BYTES,
    max_file_bytes: int | None = None,
) -> AgentContext:
    """Tests: real local-disk storage in a temporary folder, a clean fake scanner unless
    another is given, and only the LLM double a test passes in."""
    return AgentContext(
        storage=LocalDiskStorage(storage_dir, max_bytes, max_file_bytes or max_upload_bytes()),
        scanner=scanner or FakeScanner.clean(),
        llm=llm,
    )
