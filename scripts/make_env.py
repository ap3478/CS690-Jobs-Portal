"""Create .env from .env.example if it does not exist, with a fresh ERASURE_HASH_KEY (README: Run it).

An existing .env is never changed. Run from the repository root: python scripts/make_env.py
"""
from __future__ import annotations

import secrets
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
env, example = ROOT / ".env", ROOT / ".env.example"

if env.exists():
    print(".env already exists; left unchanged.")
else:
    shutil.copy(example, env)
    text = env.read_text().replace("ERASURE_HASH_KEY=\n", f"ERASURE_HASH_KEY={secrets.token_hex(32)}\n")
    env.write_text(text)
    print(".env created from .env.example with a new ERASURE_HASH_KEY. "
          "Change JOBSBOARD_SEED_PASSWORD and COMPOSE_DB_PASSWORD if you like.")
