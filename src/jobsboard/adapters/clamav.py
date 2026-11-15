"""Malware scanner adapter for Sentinel (AG-2 §4).

`scan(stream) -> ScanVerdict{infected, signature, engine_version}`. When the scanner cannot
be reached, or cannot scan the file, `scan` raises `ScannerUnavailable`; Sentinel turns
that into a `retry` (AG-2 R4), so a file is never passed as clean without a scan.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, BinaryIO, Protocol

import clamd


class ScannerUnavailable(Exception):
    """The scanner could not be reached or could not scan the file."""


@dataclass(frozen=True)
class ScanVerdict:
    infected: bool
    signature: str | None
    engine_version: str


class Scanner(Protocol):
    def scan(self, stream: BinaryIO) -> ScanVerdict: ...


class ClamdScanner:
    """Scans with a ClamAV daemon over TCP (INSTREAM). `client` is for tests."""

    def __init__(
        self, host: str, port: int, timeout_seconds: float = 30.0, client: Any = None
    ) -> None:
        self._client = client or clamd.ClamdNetworkSocket(host, port, timeout=timeout_seconds)

    def scan(self, stream: BinaryIO) -> ScanVerdict:
        try:
            engine_version = str(self._client.version()).strip()
            result = self._client.instream(stream)
        except (clamd.ClamdError, OSError) as exc:
            raise ScannerUnavailable(f"{type(exc).__name__}: {exc}") from exc
        try:
            status, signature = result["stream"]
        except (KeyError, TypeError, ValueError) as exc:
            raise ScannerUnavailable(f"unexpected clamd reply: {result!r}") from exc
        if status == "FOUND":
            return ScanVerdict(infected=True, signature=signature, engine_version=engine_version)
        if status == "OK":
            return ScanVerdict(infected=False, signature=None, engine_version=engine_version)
        raise ScannerUnavailable(f"clamd could not scan the file: {status} {signature}")


class FakeScanner:
    """Test double: always clean, always infected, or always unreachable."""

    ENGINE = "fake-clamav 0"

    def __init__(self, *, infected_with: str | None = None, unavailable: bool = False) -> None:
        self.infected_with = infected_with
        self.unavailable = unavailable
        self.scanned: list[bytes] = []

    @classmethod
    def clean(cls) -> FakeScanner:
        return cls()

    @classmethod
    def infected(cls, signature: str = "Eicar-Test-Signature") -> FakeScanner:
        return cls(infected_with=signature)

    @classmethod
    def unreachable(cls) -> FakeScanner:
        return cls(unavailable=True)

    def scan(self, stream: BinaryIO) -> ScanVerdict:
        if self.unavailable:
            raise ScannerUnavailable("ConnectionError: fake scanner is unreachable")
        self.scanned.append(stream.read())
        if self.infected_with:
            return ScanVerdict(True, self.infected_with, self.ENGINE)
        return ScanVerdict(False, None, self.ENGINE)
