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

    def ping(self) -> None:
        """Agent health (E9): return if clamd answers PONG, else raise ScannerUnavailable."""
        try:
            reply = self._client.ping()
        except (clamd.ClamdError, OSError) as exc:
            raise ScannerUnavailable(f"{type(exc).__name__}: {exc}") from exc
        if str(reply).strip() != "PONG":
            raise ScannerUnavailable(f"unexpected clamd reply: {reply!r}")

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


# The standard, harmless anti-virus test string (www.eicar.org).
EICAR = b"X5O!P%@AP[4\\PZX54(P^)7CC)7}$EICAR-STANDARD-ANTIVIRUS-TEST-FILE!$H+H*"


class FakeScanner:
    """Test double: always clean, always infected, always unreachable, or EICAR-aware (reports a
    file containing the EICAR test string as infected, like ClamAV; AG-2 §9)."""

    ENGINE = "fake-clamav 0"

    def __init__(
        self, *, infected_with: str | None = None, unavailable: bool = False, eicar: bool = False
    ) -> None:
        self.infected_with = infected_with
        self.unavailable = unavailable
        self.eicar = eicar
        self.scanned: list[bytes] = []

    @classmethod
    def eicar_aware(cls) -> FakeScanner:
        return cls(eicar=True)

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
        data = stream.read()
        self.scanned.append(data)
        if self.infected_with:
            return ScanVerdict(True, self.infected_with, self.ENGINE)
        if self.eicar and EICAR in data:
            return ScanVerdict(True, "Eicar-Test-Signature", self.ENGINE)
        return ScanVerdict(False, None, self.ENGINE)
