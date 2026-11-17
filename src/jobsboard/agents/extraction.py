"""AG-3 Scribe (extraction): plain text from a clean PDF or DOCX (docs/design/AG-3.md §6).
The text is personal data: it is never logged or put in an error message."""
from __future__ import annotations

import io
import logging
import re
import unicodedata
import zipfile
from datetime import UTC, datetime
from typing import Literal

from docx import Document
from docx.table import Table
from docx.text.paragraph import Paragraph
from pydantic import BaseModel
from pypdf import PdfReader

from jobsboard.adapters.storage import ObjectNotFound, StorageError
from jobsboard.agents.base import AgentContext, AgentResult, AgentStatus
from jobsboard.agents.security_scan import ScanResult
from jobsboard.db.documents import get_document, save_extraction
from jobsboard.db.engine import transaction

log = logging.getLogger(__name__)

_DELETE = dict.fromkeys(map(ord, "​‌‍﻿­"))
_SPACES = re.compile(r"\s+")
_PAGES = re.compile(rb"<Pages>\s*(\d+)\s*</Pages>")


class ExtractedText(BaseModel):
    document_id: str
    text: str
    method: Literal["pdf", "docx", "ocr", "pdf_ocr"]
    pages: int


def normalize_text(raw: str) -> str:
    """R4, in order: NFC; delete zero-width characters and soft hyphens; other control characters
    except line breaks become spaces; within each line, whitespace runs become one space and the
    line is stripped; two or more empty lines become one; the whole text is stripped."""
    text = unicodedata.normalize("NFC", raw).translate(_DELETE)
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = "".join(" " if unicodedata.category(c) == "Cc" and c != "\n" else c for c in text)
    lines = [_SPACES.sub(" ", line).strip() for line in text.split("\n")]
    out: list[str] = []
    for line in lines:
        if line == "" and out and out[-1] == "":
            continue
        out.append(line)
    return "\n".join(out).strip()


# --- R6 PDF -----------------------------------------------------------------------------------


def _pdf_text(data: bytes) -> tuple[str, int]:
    reader = PdfReader(io.BytesIO(data))
    pages = [page.extract_text() or "" for page in reader.pages]
    return "\n\n".join(pages), len(reader.pages)


# --- R7 DOCX ----------------------------------------------------------------------------------


def _cell_text(cell) -> str:
    parts: list[str] = []
    for child in cell._tc.iterchildren():
        tag = child.tag.rsplit("}", 1)[-1]
        if tag == "p":
            parts.append(Paragraph(child, cell).text)
        elif tag == "tbl":
            parts.append(" ".join(_table_lines(Table(child, cell))))  # a nested table, in place
    return " ".join(p for p in parts if p.strip())


def _table_lines(table: Table) -> list[str]:
    lines: list[str] = []
    for row in table.rows:
        seen: set[int] = set()
        cells: list[str] = []
        for cell in row.cells:
            if id(cell._tc) in seen:  # a merged cell python-docx repeats in the row
                continue
            seen.add(id(cell._tc))
            cells.append(_cell_text(cell))
        lines.append(" | ".join(cells))
    return lines


def _body_lines(doc) -> list[str]:
    lines: list[str] = []
    for child in doc.element.body.iterchildren():
        tag = child.tag.rsplit("}", 1)[-1]
        if tag == "p":
            lines.append(Paragraph(child, doc).text)
        elif tag == "tbl":
            lines.extend(_table_lines(Table(child, doc)))
    return lines


def _header_footer_lines(doc, attr: str) -> list[str]:
    """Every section's default, first-page and even-page header (or footer), each distinct text once."""
    texts: list[str] = []
    for section in doc.sections:
        for part in (getattr(section, attr), getattr(section, f"first_page_{attr}"),
                     getattr(section, f"even_page_{attr}")):
            if part.is_linked_to_previous:
                continue
            text = "\n".join(p.text for p in part.paragraphs).strip()
            if text and text not in texts:
                texts.append(text)
    return texts


def _docx_text(data: bytes) -> tuple[str, int]:
    doc = Document(io.BytesIO(data))
    lines = _header_footer_lines(doc, "header") + _body_lines(doc) + _header_footer_lines(doc, "footer")
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        try:
            match = _PAGES.search(z.read("docProps/app.xml"))
        except KeyError:
            match = None
    return "\n".join(lines), int(match.group(1)) if match else 1


# --- R8 to R11 OCR (S-14) ---------------------------------------------------------------------

OCR_TIMEOUT_SECONDS = 20  # per page; 10 pages stay under the 300 s job lock (S-14 D4)
OCR_MAX_PAGES = 10
OCR_DPI = 200
OCR_MIN_WORDS = 20


class OcrFailed(Exception):
    """R10: any Tesseract failure; `missing` when the binary is not installed."""

    def __init__(self, kind: str, *, missing: bool = False) -> None:
        super().__init__(kind)
        self.kind = kind
        self.missing = missing


def ocr_words(text: str) -> int:
    """R10: whitespace tokens holding at least 3 letters (`str.isalpha`)."""
    return sum(1 for token in text.split() if sum(ch.isalpha() for ch in token) >= 3)


def _tesseract(image) -> str:
    import pytesseract

    try:
        return pytesseract.image_to_string(image, lang="eng", timeout=OCR_TIMEOUT_SECONDS)
    except pytesseract.TesseractNotFoundError:
        raise OcrFailed("tesseract missing", missing=True) from None
    except RuntimeError as exc:  # pytesseract's timeout, and TesseractError (a RuntimeError)
        raise OcrFailed(type(exc).__name__) from None


def _prepare_image(data: bytes):
    """R8 format steps: first frame, EXIF orientation, transparency onto white, RGB."""
    from PIL import Image, ImageOps

    import jobsboard.images  # noqa: F401  (sets the 40,000,000-pixel limit)

    img = Image.open(io.BytesIO(data))
    img.seek(0)
    try:
        img = ImageOps.exif_transpose(img)
    except Exception:  # noqa: BLE001 - malformed EXIF: skip the orientation step
        log.info("extraction: EXIF orientation skipped")
    has_alpha = img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info)
    if has_alpha:
        rgba = img.convert("RGBA")
        white = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
        img = Image.alpha_composite(white, rgba)
    return img.convert("RGB")


def _image_ocr(data: bytes) -> str:
    try:
        image = _prepare_image(data)
    except Exception as exc:  # noqa: BLE001 - R3: Pillow cannot read it
        raise ValueError(f"image: {type(exc).__name__}") from None
    return _tesseract(image)


def _pdf_ocr(data: bytes) -> tuple[str, int]:
    """R9: render the first 10 pages at 200 dpi (greyscale, /Rotate honoured, no annotations or
    forms; capped at 40,000,000 pixels) and OCR each. Returns (text, pages OCR'd)."""
    import math

    import pypdfium2

    from jobsboard.images import MAX_PIXELS

    try:
        pdf = pypdfium2.PdfDocument(data)
    except Exception as exc:  # noqa: BLE001 - R3
        raise ValueError(f"pdfium: {type(exc).__name__}") from None
    texts: list[str] = []
    count = min(len(pdf), OCR_MAX_PAGES)
    for i in range(count):
        page = pdf[i]
        width, height = page.get_size()  # points
        scale = OCR_DPI / 72
        if width * scale * height * scale > MAX_PIXELS:
            scale = math.sqrt(MAX_PIXELS / (width * height)) * 0.999
        try:
            image = page.render(scale=scale, grayscale=True, draw_annots=False, may_draw_forms=False).to_pil()
        except Exception as exc:  # noqa: BLE001 - R3
            raise ValueError(f"pdfium render: {type(exc).__name__}") from None
        texts.append(_tesseract(image))
    return "\n\n".join(texts), count


def log_tesseract_version() -> None:
    """R11: once, when the worker starts."""
    try:
        import pytesseract

        log.info("OCR: tesseract %s", pytesseract.get_tesseract_version())
    except Exception:  # noqa: BLE001
        log.error("OCR: tesseract is not installed; image uploads will fail and scanned PDFs go to review")


# --- the agent --------------------------------------------------------------------------------


class ExtractionAgent:
    name = "extraction"

    def run(self, input: ScanResult, ctx: AgentContext) -> AgentResult[ExtractedText]:
        if not input.storage_key.startswith("clean/"):  # R1: a bug, never a normal outcome
            raise ValueError(f"extraction reads only clean/ files, got {input.storage_key!r}")
        storage = ctx.storage
        if storage is None:
            return AgentResult[ExtractedText](status=AgentStatus.RETRY, reason="no storage configured")

        with transaction() as s:  # R5: already extracted
            row = get_document(s, input.document_id)
            if row is not None and row.extracted_text is not None:
                return AgentResult[ExtractedText](status=AgentStatus.OK, output=ExtractedText(
                    document_id=row.id, text=row.extracted_text, method=row.extraction_method or input.detected_type,
                    pages=row.pages or 0))

        try:
            with storage.open(input.storage_key) as f:
                data = f.read()
        except ObjectNotFound:
            return AgentResult[ExtractedText](status=AgentStatus.RETRY, reason="clean file missing")
        except (StorageError, OSError) as exc:
            return AgentResult[ExtractedText](status=AgentStatus.RETRY, reason=f"storage error: {type(exc).__name__}")

        started = datetime.now(UTC)
        method, ocr_pages = input.detected_type, 0
        try:
            if input.detected_type in ("jpeg", "png"):  # R8
                raw, pages, method, ocr_pages = _image_ocr(data), 1, "ocr", 1
            elif input.detected_type == "pdf":
                raw, pages = _pdf_text(data)
                if not normalize_text(raw):  # R9: no text layer at all
                    try:
                        raw, ocr_pages = _pdf_ocr(data)
                        method = "pdf_ocr"
                    except OcrFailed as exc:
                        if not exc.missing:
                            raise
                        # No OCR on this machine: keep R2's behaviour for an empty PDF (S-14 §8 D6).
                        log.error("extraction for document %s: tesseract missing, scanned PDF not OCR'd",
                                  input.document_id)
            else:
                raw, pages = _docx_text(data)
        except OcrFailed as exc:  # R10: retry; the partial work is dropped
            if exc.missing:
                log.error("extraction for document %s: tesseract is not installed", input.document_id)
            return AgentResult[ExtractedText](status=AgentStatus.RETRY, reason=f"ocr failed: {exc.kind}")
        except Exception as exc:  # noqa: BLE001 - R3: any reader failure means a damaged file
            log.info("extraction refused document %s: corrupt (%s)", input.document_id, type(exc).__name__)
            return AgentResult[ExtractedText](status=AgentStatus.REJECT, reason="corrupt")

        text = normalize_text(raw)
        words = ocr_words(text)
        if method in ("ocr", "pdf_ocr"):
            log.info("extraction for document %s: %s, %d pages, %d OCR'd, %d words, %.1f s", input.document_id,
                     method, pages, ocr_pages, words, (datetime.now(UTC) - started).total_seconds())
            if pages > ocr_pages and method == "pdf_ocr":
                log.info("extraction for document %s: only the first %d of %d pages were OCR'd",
                         input.document_id, ocr_pages, pages)
            if words < OCR_MIN_WORDS:  # R10
                return AgentResult[ExtractedText](status=AgentStatus.NEEDS_REVIEW, reason="no_text")
        if not text:  # R2
            return AgentResult[ExtractedText](status=AgentStatus.NEEDS_REVIEW, reason="no_text")
        with transaction() as s:
            save_extraction(s, input.document_id, text=text, method=method, pages=pages, now=datetime.now(UTC))
        log.info("extraction done for document %s: %d pages", input.document_id, pages)
        return AgentResult[ExtractedText](status=AgentStatus.OK, output=ExtractedText(
            document_id=input.document_id, text=text, method=method, pages=pages))
