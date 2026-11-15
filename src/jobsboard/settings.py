"""Application settings (implementation_plan_v2.md §3.6).

Values come from environment variables, or from a `.env` file at the repository root when a
variable is not set in the environment. Only settings that running code uses live here; named
settings from `backlog/backlog.md` are added when the code that reads them is built, and none
gets a value the team has not agreed.
"""
from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
ENV_FILE = REPO_ROOT / ".env"


class SettingsError(RuntimeError):
    """A required setting is missing."""


def read_env_file(path: Path = ENV_FILE) -> dict[str, str]:
    """Parse simple KEY=VALUE lines; blank lines and lines starting with # are skipped."""
    values: dict[str, str] = {}
    if not path.is_file():
        return values
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        values[key.strip()] = value.strip().strip('"').strip("'")
    return values


def get_value(name: str) -> str | None:
    """Return a setting from the environment first, then from `.env`."""
    value = os.environ.get(name)
    if value:
        return value
    return read_env_file().get(name) or None


@dataclass(frozen=True)
class Settings:
    database_url: str


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    database_url = get_value("JOBSBOARD_DATABASE_URL")
    if not database_url:
        raise SettingsError(
            "JOBSBOARD_DATABASE_URL is not set. Copy .env.example to .env and fill it in "
            "(see README: Database setup)."
        )
    return Settings(database_url=database_url)
