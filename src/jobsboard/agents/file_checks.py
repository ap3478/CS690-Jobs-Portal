"""Sentinel's structural checks, R3 to R5c (docs/design/AG-2.md §6). Pure functions on the file's
bytes and AG-1's detected type: no database, no storage, no logging of contents.

`check(data, detected_type)` returns the first refusal reason that applies, or None:
R3 "encrypted", R4 "corrupt", R5a "zip_bomb", R5b/R5c "active_content". R1 (malware) and R2
(unsupported type) are checked by the agent before this.
"""
from __future__ import annotations

import io
import re
import zipfile
import zlib
from xml.etree import ElementTree

from pypdf import PdfReader
from pypdf.generic import ArrayObject, DictionaryObject, IndirectObject

# R5a limits (MiB; "over" means strictly greater).
MAX_UNCOMPRESSED = 100 * 1024 * 1024
MAX_RATIO = 100
MAX_ENTRIES = 10_000
CHUNK = 64 * 1024

_RELS_NS = "{http://schemas.openxmlformats.org/package/2006/relationships}"
_TYPES_NS = "{http://schemas.openxmlformats.org/package/2006/content-types}"
_EXTERNAL_RISKY = ("/attachedTemplate", "/oleObject", "/subDocument")
_MAIN_PART = "/word/document.xml"
_DOCTYPE = re.compile(rb"<!DOCTYPE", re.IGNORECASE)
_BAD_ACTIONS = {"/JavaScript", "/Launch"}
_BAD_ANNOTS = {"/FileAttachment", "/RichMedia"}


class _Refuse(Exception):
    def __init__(self, reason: str) -> None:
        super().__init__(reason)
        self.reason = reason


def check(data: bytes, detected_type: str) -> str | None:
    try:
        if detected_type == "ole":
            raise _Refuse("encrypted")  # password-protected Office file or old .doc (R3)
        if detected_type == "pdf":
            _check_pdf(data)
        elif detected_type == "docx":
            _check_docx(data)
    except _Refuse as r:
        return r.reason
    return None


# --- DOCX: R4, R5a, R5b -------------------------------------------------------------------------


def _check_docx(data: bytes) -> None:
    try:
        z = zipfile.ZipFile(io.BytesIO(data))
    except (zipfile.BadZipFile, OSError, ValueError):
        raise _Refuse("corrupt") from None
    with z:
        infos = z.infolist()
        if len(infos) > MAX_ENTRIES:
            raise _Refuse("zip_bomb")
        xml_parts = _decompress_all(z, infos, len(data))
        _check_docx_parts(z.namelist(), xml_parts)


def _decompress_all(z: zipfile.ZipFile, infos: list[zipfile.ZipInfo], size_on_disk: int) -> dict[str, bytes]:
    """R5a: decompress every entry with a running cap, never trusting the headers. Returns the
    [Content_Types].xml and .rels parts, which R5b reads."""
    limit = min(MAX_UNCOMPRESSED, MAX_RATIO * max(size_on_disk, 1))
    total = 0
    keep: dict[str, bytes] = {}
    for info in infos:
        wanted = info.filename == "[Content_Types].xml" or info.filename.endswith(".rels")
        parts: list[bytes] = []
        try:
            with z.open(info) as f:
                while chunk := f.read(CHUNK):
                    total += len(chunk)
                    if total > limit:
                        raise _Refuse("zip_bomb")
                    if wanted:
                        parts.append(chunk)
        except (zipfile.BadZipFile, zlib.error, OSError, EOFError, NotImplementedError, RuntimeError):
            raise _Refuse("corrupt") from None
        if wanted:
            keep[info.filename] = b"".join(parts)
    return keep


def _parse(xml: bytes) -> ElementTree.Element:
    if _DOCTYPE.search(xml):  # OOXML parts never have one; refusing it rules out entity tricks
        raise _Refuse("corrupt")
    try:
        return ElementTree.fromstring(xml)
    except ElementTree.ParseError:
        raise _Refuse("corrupt") from None


def _check_docx_parts(names: list[str], xml_parts: dict[str, bytes]) -> None:
    """R5b (D3, decided by Aditya Pothuri 2026-11-15)."""
    for name in names:
        lower = name.lower()
        if lower.rsplit("/", 1)[-1] == "vbaproject.bin" or lower.startswith(("word/activex/", "word/embeddings/")):
            raise _Refuse("active_content")

    types = xml_parts.get("[Content_Types].xml")
    if types is None:
        raise _Refuse("corrupt")
    for override in _parse(types).iter(f"{_TYPES_NS}Override"):
        if override.get("PartName") == _MAIN_PART:
            content_type = (override.get("ContentType") or "").lower()
            if "macroenabled" in content_type or ".template." in content_type:
                raise _Refuse("active_content")

    for name, xml in xml_parts.items():
        if not name.endswith(".rels"):
            continue
        for rel in _parse(xml).iter(f"{_RELS_NS}Relationship"):
            kind = rel.get("Type") or ""
            if kind.endswith("/aFChunk"):
                raise _Refuse("active_content")
            if rel.get("TargetMode") == "External" and kind.endswith(_EXTERNAL_RISKY):
                raise _Refuse("active_content")


# --- PDF: R3, R4, R5c ---------------------------------------------------------------------------


def _resolve(obj):
    while isinstance(obj, IndirectObject):
        obj = obj.get_object()
    return obj


def _check_pdf(data: bytes) -> None:
    try:
        reader = PdfReader(io.BytesIO(data), strict=False)
        if reader.is_encrypted:
            raise _Refuse("encrypted")  # R3
        pages = list(reader.pages)
        root = _resolve(reader.trailer["/Root"])
    except _Refuse:
        raise
    except Exception:  # noqa: BLE001 - R4: anything pypdf cannot read is damaged
        raise _Refuse("corrupt") from None
    try:
        _check_pdf_objects(root, pages)
    except _Refuse:
        raise
    except Exception:  # noqa: BLE001 - a structure pypdf cannot walk is damaged
        raise _Refuse("corrupt") from None


def _bad_action(action, depth: int = 0) -> bool:
    """An action whose /S is JavaScript or Launch, here or in its /Next chain."""
    action = _resolve(action)
    if depth > 50:
        return True  # an absurdly long chain is not a resume
    if isinstance(action, ArrayObject):
        return any(_bad_action(a, depth + 1) for a in action)
    if not isinstance(action, DictionaryObject):
        return False
    if _resolve(action.get("/S")) in _BAD_ACTIONS:
        return True
    return "/Next" in action and _bad_action(action["/Next"], depth + 1)


def _bad_aa(holder: DictionaryObject) -> bool:
    aa = _resolve(holder.get("/AA"))
    return isinstance(aa, DictionaryObject) and any(_bad_action(v) for v in aa.values())


def _check_pdf_objects(root: DictionaryObject, pages: list) -> None:
    """R5c."""
    names = _resolve(root.get("/Names"))
    if isinstance(names, DictionaryObject) and ("/JavaScript" in names or "/EmbeddedFiles" in names):
        raise _Refuse("active_content")
    if "/OpenAction" in root and _bad_action(root["/OpenAction"]):
        raise _Refuse("active_content")
    if _bad_aa(root):
        raise _Refuse("active_content")
    form = _resolve(root.get("/AcroForm"))
    if isinstance(form, DictionaryObject) and "/XFA" in form:
        raise _Refuse("active_content")
    for page in pages:
        page = _resolve(page)
        if _bad_aa(page):
            raise _Refuse("active_content")
        for annot in _resolve(page.get("/Annots")) or []:
            annot = _resolve(annot)
            if not isinstance(annot, DictionaryObject):
                continue
            if _resolve(annot.get("/Subtype")) in _BAD_ANNOTS:
                raise _Refuse("active_content")
            if ("/A" in annot and _bad_action(annot["/A"])) or _bad_aa(annot):
                raise _Refuse("active_content")
