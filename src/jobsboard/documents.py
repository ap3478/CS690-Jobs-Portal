"""S-8 resume upload: rules that need no database or storage (docs/design/S-8.md §4 to §8)."""
from __future__ import annotations

import unicodedata

MAX_DOCUMENTS = 5  # per application (D2)
MAX_FILENAME = 255

# D7: refusal reason code -> the message shown to the applicant and recruiters.
REFUSAL_MESSAGES = {
    "empty": "file refused: the file is empty",
    "malware": "file refused: failed security scan",
    "zip_bomb": "file refused: failed security scan",
    "unsupported_type": "file refused: not a PDF, DOCX, JPEG or PNG file",
    "image_too_large": "file refused: the image is too large",
    "encrypted": "file refused: the file is password-protected",
    "corrupt": "file refused: the file is damaged",
    "active_content": "file refused: active content (macros, scripts or embedded objects)",
}

CONTENT_TYPES = {
    "pdf": "application/pdf",
    "docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "jpeg": "image/jpeg",
    "png": "image/png",
}


class DocumentError(Exception):
    """Base class for S-8 errors."""


class ApplicationClosed(DocumentError):
    def __init__(self, application_id: str) -> None:
        super().__init__(f"application is closed: {application_id}")
        self.application_id = application_id


class TooManyDocuments(DocumentError):
    def __init__(self, application_id: str, maximum: int = MAX_DOCUMENTS) -> None:
        super().__init__(f"application {application_id} already has {maximum} documents")
        self.application_id = application_id
        self.maximum = maximum


class DocumentNotFound(DocumentError):
    def __init__(self, document_id: str) -> None:
        super().__init__(f"document not found: {document_id}")
        self.document_id = document_id


def clean_filename(name: str | None) -> str:
    """S-8 §5: the last path component, control characters removed, at most 255 characters,
    "upload" if nothing is left. Stored and shown, never trusted."""
    last = (name or "").replace("\\", "/").rsplit("/", 1)[-1]
    kept = "".join(ch for ch in last if unicodedata.category(ch) != "Cc").strip()
    return kept[:MAX_FILENAME] or "upload"


def derive_status(scan_status: str, latest_run_status: str | None) -> str:
    """D6: processing, clean, refused or failed."""
    if scan_status == "refused":
        return "refused"
    if scan_status == "clean":
        return "clean"
    if latest_run_status == "failed":
        return "failed"
    return "processing"
