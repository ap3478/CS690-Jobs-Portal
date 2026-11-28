"""Wait until a TCP port or an HTTP URL answers (used by the Makefile; no extra tools needed).

    python scripts/wait_for.py tcp 127.0.0.1 5433 [seconds]
    python scripts/wait_for.py http http://127.0.0.1:8000/openapi.json [seconds]
"""
from __future__ import annotations

import socket
import sys
import time
import urllib.request


def ready(kind: str, args: list[str]) -> bool:
    try:
        if kind == "tcp":
            with socket.create_connection((args[0], int(args[1])), timeout=2):
                return True
        with urllib.request.urlopen(args[0], timeout=3):
            return True
    except OSError:
        return False


kind, rest = sys.argv[1], sys.argv[2:]
need = 2 if kind == "tcp" else 1
limit = float(rest[need]) if len(rest) > need else 300.0
deadline = time.monotonic() + limit
while not ready(kind, rest[:need]):
    if time.monotonic() > deadline:
        sys.exit(f"gave up after {limit:.0f}s waiting for {' '.join(rest[:need])}")
    time.sleep(2)
print(f"ready: {' '.join(rest[:need])}")
