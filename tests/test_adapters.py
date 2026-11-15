"""Adapters for outside services (plan v2 Phase 0 step 4): local disk storage with its
2 GiB cap, the ClamAV scanner and the LLM double. Infrastructure tests, not AC tests."""
from __future__ import annotations

import hashlib
import io
import os
import socket

import clamd
import pytest

from jobsboard.adapters.clamav import ClamdScanner, FakeScanner, ScannerUnavailable
from jobsboard.adapters.context import build_context, fake_context
from jobsboard.adapters.llm import LLMRequest, LLMUnavailable, ScriptedLLM
from jobsboard.adapters.storage import (
    FileTooLarge,
    InvalidKey,
    LocalDiskStorage,
    ObjectNotFound,
    StorageFull,
)
from jobsboard.settings import (
    DEFAULT_STORAGE_MAX_BYTES,
    clamd_settings,
    max_upload_bytes,
)

# --- local disk storage --------------------------------------------------------------------


@pytest.fixture
def storage(tmp_path) -> LocalDiskStorage:
    return LocalDiskStorage(tmp_path / "storage", max_bytes=10_000, max_file_bytes=9_500)


def test_default_limit_is_2_gib():
    assert DEFAULT_STORAGE_MAX_BYTES == 2 * 1024**3 == 2_147_483_648


def test_stored_bytes_come_back_identical_with_their_hash(storage):
    data = os.urandom(5000)
    stored = storage.put("quarantine/app-1/doc-1", io.BytesIO(data))

    assert (stored.size, stored.sha256) == (5000, hashlib.sha256(data).hexdigest())
    with storage.open("quarantine/app-1/doc-1") as f:
        assert f.read() == data


def test_stored_bytes_survive_a_new_storage_object(storage):
    storage.put("clean/app-1/doc-1", io.BytesIO(b"resume"))
    again = LocalDiskStorage(storage.root, storage.max_bytes, storage.max_file_bytes)  # restart
    with again.open("clean/app-1/doc-1") as f:
        assert f.read() == b"resume"


def test_move_from_quarantine_to_clean(storage):
    storage.put("quarantine/app-1/doc-1", io.BytesIO(b"resume"))
    storage.move("quarantine/app-1/doc-1", "clean/app-1/doc-1")

    assert storage.keys() == ["clean/app-1/doc-1"]
    with pytest.raises(ObjectNotFound):
        storage.open("quarantine/app-1/doc-1")
    with pytest.raises(ObjectNotFound):
        storage.move("quarantine/app-1/doc-1", "clean/app-1/doc-1")


def test_delete_is_safe_to_repeat(storage):
    storage.put("uploads/app-1/u1", io.BytesIO(b"x"))
    assert storage.delete("uploads/app-1/u1") is True
    assert storage.delete("uploads/app-1/u1") is False
    assert storage.keys() == []


def test_delete_prefix_removes_one_application_in_every_area(storage):
    for key in ["uploads/app-1/u1", "quarantine/app-1/d1", "clean/app-1/d2", "clean/app-2/d3"]:
        storage.put(key, io.BytesIO(b"x"))

    deleted = sum(storage.delete_prefix(f"{area}/app-1/") for area in ("uploads", "quarantine", "clean"))
    assert deleted == 3
    assert storage.keys() == ["clean/app-2/d3"]
    assert not (storage.root / "clean" / "app-1").exists()  # no empty folders left behind


@pytest.mark.parametrize(
    "key",
    ["", "clean", "secret/app-1/d1", "clean/../../etc/passwd", "clean/app-1/../d1",
     "/clean/app-1/d1", "clean//d1", "clean\\app-1\\d1", "clean/./d1"],
)
def test_bad_keys_are_refused(storage, key):
    with pytest.raises(InvalidKey):
        storage.put(key, io.BytesIO(b"x"))
    with pytest.raises(InvalidKey):
        storage.open(key)


def test_a_save_over_the_limit_is_refused_and_leaves_nothing(storage):
    storage.put("clean/app-1/d1", io.BytesIO(b"a" * 6000))

    with pytest.raises(StorageFull) as err:
        storage.put("clean/app-1/d2", io.BytesIO(b"b" * 4001))  # 6000 + 4001 > 10000
    assert (err.value.max_bytes, err.value.used_bytes) == (10_000, 6000)
    assert storage.keys() == ["clean/app-1/d1"]
    assert list((storage.root / ".tmp").iterdir()) == []  # no partial file
    assert storage.used_bytes() == 6000

    storage.put("clean/app-1/d2", io.BytesIO(b"b" * 4000))  # exactly at the limit is fine
    assert storage.used_bytes() == 10_000


def test_default_limit_per_file_is_10_mib(monkeypatch):
    monkeypatch.delenv("MAX_UPLOAD_MB", raising=False)
    assert max_upload_bytes() == 10 * 1024**2 == 10_485_760


def test_a_file_exactly_at_the_per_file_limit_is_accepted_and_one_byte_more_is_refused(tmp_path):
    storage = LocalDiskStorage(tmp_path / "s", max_bytes=DEFAULT_STORAGE_MAX_BYTES,
                               max_file_bytes=max_upload_bytes())
    limit = max_upload_bytes()

    stored = storage.put("uploads/app-1/ok", io.BytesIO(b"a" * limit))
    assert stored.size == limit

    with pytest.raises(FileTooLarge) as err:
        storage.put("uploads/app-1/big", io.BytesIO(b"b" * (limit + 1)))
    assert err.value.max_file_bytes == limit
    assert storage.keys() == ["uploads/app-1/ok"]
    assert list((storage.root / ".tmp").iterdir()) == []  # no partial file
    assert storage.used_bytes() == limit


def test_the_per_file_limit_applies_even_with_room_under_the_total(storage):
    with pytest.raises(FileTooLarge):
        storage.put("clean/app-1/d1", io.BytesIO(b"a" * 9_501))  # total limit is 10_000
    assert storage.keys() == []


def test_space_is_available_again_after_a_delete(storage):
    storage.put("clean/app-1/d1", io.BytesIO(b"a" * 9000))
    with pytest.raises(StorageFull):
        storage.put("clean/app-1/d2", io.BytesIO(b"b" * 2000))
    storage.delete("clean/app-1/d1")
    storage.put("clean/app-1/d2", io.BytesIO(b"b" * 2000))


def test_replacing_a_file_counts_only_the_new_size(storage):
    storage.put("clean/app-1/d1", io.BytesIO(b"a" * 9000))
    storage.put("clean/app-1/d1", io.BytesIO(b"b" * 9400))  # replaces, so 9400 in use
    assert storage.used_bytes() == 9400


# --- ClamAV scanner ------------------------------------------------------------------------


class FakeClamdSocket:
    def __init__(self, reply=None, error: Exception | None = None) -> None:
        self.reply = reply
        self.error = error

    def version(self) -> str:
        if self.error:
            raise self.error
        return "ClamAV 1.4.1/27400"

    def instream(self, stream):
        stream.read()
        return self.reply


def _scanner(**kw) -> ClamdScanner:
    return ClamdScanner("127.0.0.1", 3310, client=FakeClamdSocket(**kw))


def test_clamd_clean_file():
    verdict = _scanner(reply={"stream": ("OK", None)}).scan(io.BytesIO(b"resume"))
    assert (verdict.infected, verdict.signature, verdict.engine_version) == (False, None, "ClamAV 1.4.1/27400")


def test_clamd_infected_file():
    verdict = _scanner(reply={"stream": ("FOUND", "Eicar-Test-Signature")}).scan(io.BytesIO(b"x"))
    assert (verdict.infected, verdict.signature) == (True, "Eicar-Test-Signature")


@pytest.mark.parametrize(
    "kw",
    [
        {"error": clamd.ConnectionError("Error 61 connecting 127.0.0.1:3310. Connection refused.")},
        {"error": TimeoutError("timed out")},
        {"reply": {"stream": ("ERROR", "INSTREAM size limit exceeded")}},
        {"reply": {}},
    ],
)
def test_clamd_problems_raise_scanner_unavailable(kw):
    with pytest.raises(ScannerUnavailable):
        _scanner(**kw).scan(io.BytesIO(b"x"))


def test_fake_scanner_modes():
    assert FakeScanner.clean().scan(io.BytesIO(b"x")).infected is False
    assert FakeScanner.infected("Win.Test").scan(io.BytesIO(b"x")).signature == "Win.Test"
    with pytest.raises(ScannerUnavailable):
        FakeScanner.unreachable().scan(io.BytesIO(b"x"))


def _clamd_running() -> bool:
    cfg = clamd_settings()
    try:
        with socket.create_connection((cfg.host, cfg.port), timeout=0.5):
            return True
    except OSError:
        return False


@pytest.mark.skipif(not _clamd_running(), reason="live ClamAV check: no clamd listening")
def test_live_clamd_detects_the_eicar_test_file():
    # The standard harmless test string every anti-virus engine reports as infected.
    eicar = b"X5O!P%@AP[4\\PZX54(P^)7CC)7}$EICAR-STANDARD-ANTIVIRUS-TEST-FILE!$H+H*"
    cfg = clamd_settings()
    scanner = ClamdScanner(cfg.host, cfg.port, cfg.timeout_seconds)
    assert scanner.scan(io.BytesIO(eicar)).infected is True
    assert scanner.scan(io.BytesIO(b"plain resume text")).infected is False


# --- LLM double ----------------------------------------------------------------------------


def test_scripted_llm_replies_in_order_and_records_requests():
    llm = ScriptedLLM('{"skills": ["Java"]}', LLMUnavailable("timeout"))

    assert llm.complete("system", "redacted text").text == '{"skills": ["Java"]}'
    with pytest.raises(LLMUnavailable):
        llm.complete("system", "second")
    assert llm.requests == [LLMRequest("system", "redacted text"), LLMRequest("system", "second")]
    with pytest.raises(AssertionError):
        llm.complete("system", "nothing queued")


# --- contexts ------------------------------------------------------------------------------


def test_fake_context_uses_disk_storage_a_clean_scanner_and_no_llm(tmp_path):
    ctx = fake_context(tmp_path)
    assert isinstance(ctx.storage, LocalDiskStorage)
    assert ctx.scanner.scan(io.BytesIO(b"x")).infected is False
    assert ctx.llm is None


def test_worker_context_has_no_llm_until_a_provider_is_approved(tmp_path, monkeypatch):
    monkeypatch.setenv("JOBSBOARD_STORAGE_DIR", str(tmp_path / "s"))
    ctx = build_context()
    assert isinstance(ctx.storage, LocalDiskStorage)
    assert ctx.storage.root == tmp_path / "s"
    assert ctx.storage.max_bytes == DEFAULT_STORAGE_MAX_BYTES
    assert ctx.storage.max_file_bytes == max_upload_bytes()
    assert isinstance(ctx.scanner, ClamdScanner)
    assert ctx.llm is None  # Q-13
