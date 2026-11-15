"""File storage for uploaded documents (plan v2 §3.5; S-8; AG-1, AG-2, AG-9).

Files live on local disk only (no cloud storage), under three areas:

- `uploads/`    where the portal streams the raw upload before Porter (AG-1) checks it,
- `quarantine/` checked by Porter, waiting for Sentinel's scan (AG-2),
- `clean/`      passed the scan; the only area later stages read (AG-3 R1).

Keys look like `area/application_id/name`, so erasure can delete one application's files
in every area by prefix. Two limits apply to every save, and a refused save leaves no
partial file behind:

- one file may not exceed `max_file_bytes` (`MAX_UPLOAD_MB`, 10 MiB by default, A-12):
  `FileTooLarge`; Porter reports this as `reject` "too_large" (AG-1 R2);
- all stored files together may not exceed `max_bytes` (2 GiB by default): `StorageFull`.
"""
from __future__ import annotations

import hashlib
import os
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import BinaryIO, Protocol

AREAS = ("uploads", "quarantine", "clean")
CHUNK = 1024 * 1024
_TMP = ".tmp"


class StorageError(Exception):
    """Base class for storage errors."""


class InvalidKey(StorageError):
    def __init__(self, key: str) -> None:
        super().__init__(f"invalid storage key: {key!r}")
        self.key = key


class ObjectNotFound(StorageError):
    def __init__(self, key: str) -> None:
        super().__init__(f"no stored object at {key}")
        self.key = key


class FileTooLarge(StorageError):
    def __init__(self, max_file_bytes: int) -> None:
        super().__init__(f"file is larger than the {max_file_bytes}-byte limit per file")
        self.max_file_bytes = max_file_bytes


class StorageFull(StorageError):
    def __init__(self, max_bytes: int, used_bytes: int) -> None:
        super().__init__(f"storage limit of {max_bytes} bytes reached ({used_bytes} in use)")
        self.max_bytes = max_bytes
        self.used_bytes = used_bytes


@dataclass(frozen=True)
class StoredObject:
    key: str
    size: int
    sha256: str


class Storage(Protocol):
    def put(self, key: str, stream: BinaryIO) -> StoredObject: ...

    def open(self, key: str) -> BinaryIO: ...

    def move(self, src: str, dst: str) -> None: ...

    def delete(self, key: str) -> bool: ...

    def delete_prefix(self, prefix: str) -> int: ...

    def keys(self, prefix: str = "") -> list[str]: ...

    def used_bytes(self) -> int: ...


def validate_key(key: str) -> list[str]:
    """Return the key's parts, or raise InvalidKey. A key is `area/...name` with at least
    two parts, a known area, and no empty, `.` or `..` part (so it cannot leave the root)."""
    if not key or "\\" in key or "\x00" in key or key.startswith("/"):
        raise InvalidKey(key)
    parts = key.split("/")
    if len(parts) < 2 or parts[0] not in AREAS or any(p in ("", ".", "..") for p in parts):
        raise InvalidKey(key)
    return parts


class LocalDiskStorage:
    """Storage on local disk under `root`: at most `max_file_bytes` per file and
    `max_bytes` in total.

    The cap is checked against the files on disk at the time of each save. Two processes
    saving at the same moment can overshoot it by at most one file; that is accepted.
    Files are flushed to disk (fsync) before they become visible under their key, so a
    stored file survives a restart (proposal upload-reliability measure).
    """

    def __init__(self, root: Path, max_bytes: int, max_file_bytes: int) -> None:
        if max_bytes <= 0 or max_file_bytes <= 0:
            raise ValueError("max_bytes and max_file_bytes must be positive")
        self.root = Path(root)
        self.max_bytes = max_bytes
        self.max_file_bytes = max_file_bytes
        self.root.mkdir(parents=True, exist_ok=True)

    # -- paths ------------------------------------------------------------------------

    def _path(self, key: str) -> Path:
        parts = validate_key(key)
        path = self.root.joinpath(*parts)
        if self.root.resolve() not in path.resolve().parents:
            raise InvalidKey(key)
        return path

    def _key(self, path: Path) -> str:
        return path.relative_to(self.root).as_posix()

    # -- Storage ----------------------------------------------------------------------

    def put(self, key: str, stream: BinaryIO) -> StoredObject:
        dest = self._path(key)
        replaced = dest.stat().st_size if dest.is_file() else 0
        used = self.used_bytes() - replaced
        room = self.max_bytes - used

        tmp_dir = self.root / _TMP
        tmp_dir.mkdir(exist_ok=True)
        tmp = tmp_dir / uuid.uuid4().hex
        digest = hashlib.sha256()
        size = 0
        try:
            with open(tmp, "wb") as out:
                while chunk := stream.read(CHUNK):
                    size += len(chunk)
                    if size > self.max_file_bytes:
                        raise FileTooLarge(self.max_file_bytes)
                    if size > room:
                        raise StorageFull(self.max_bytes, used)
                    digest.update(chunk)
                    out.write(chunk)
                out.flush()
                os.fsync(out.fileno())
            dest.parent.mkdir(parents=True, exist_ok=True)
            os.replace(tmp, dest)
        finally:
            tmp.unlink(missing_ok=True)
        return StoredObject(key=key, size=size, sha256=digest.hexdigest())

    def open(self, key: str) -> BinaryIO:
        path = self._path(key)
        if not path.is_file():
            raise ObjectNotFound(key)
        return open(path, "rb")

    def move(self, src: str, dst: str) -> None:
        src_path, dst_path = self._path(src), self._path(dst)
        if not src_path.is_file():
            raise ObjectNotFound(src)
        dst_path.parent.mkdir(parents=True, exist_ok=True)
        os.replace(src_path, dst_path)
        self._prune(src_path.parent)

    def delete(self, key: str) -> bool:
        path = self._path(key)
        if not path.is_file():
            return False
        path.unlink()
        self._prune(path.parent)
        return True

    def delete_prefix(self, prefix: str) -> int:
        """Delete every object whose key starts with `prefix` (which must name an area)."""
        if prefix.split("/", 1)[0] not in AREAS:
            raise InvalidKey(prefix)
        count = 0
        for key in self.keys(prefix):
            count += self.delete(key)
        return count

    def keys(self, prefix: str = "") -> list[str]:
        found: list[str] = []
        for area in AREAS:
            base = self.root / area
            if not base.is_dir():
                continue
            for path in base.rglob("*"):
                if path.is_file():
                    key = self._key(path)
                    if key.startswith(prefix):
                        found.append(key)
        return sorted(found)

    def used_bytes(self) -> int:
        total = 0
        for area in AREAS:
            base = self.root / area
            if base.is_dir():
                total += sum(p.stat().st_size for p in base.rglob("*") if p.is_file())
        return total

    def _prune(self, directory: Path) -> None:
        """Remove empty folders left behind, up to (not including) the area folder."""
        while directory != self.root and directory.parent != self.root:
            try:
                directory.rmdir()
            except OSError:
                return
            directory = directory.parent
