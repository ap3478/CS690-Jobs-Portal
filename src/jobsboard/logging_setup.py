"""Send the app's and the worker's own log lines (`jobsboard.*`) to standard error, so they show in
`docker compose logs`. Only the logging set-up: what is logged, and what is left out of log lines
(names, emails, file contents), stays as each module wrote it.

`LOG_LEVEL` (environment or `.env`) sets the level; INFO by default."""
from __future__ import annotations

import logging
import sys

from jobsboard.settings import get_value

_HANDLER_NAME = "jobsboard-stderr"
FORMAT = "%(asctime)s %(levelname)s %(name)s: %(message)s"


def configure() -> None:
    """Idempotent: a second call changes nothing. Other libraries' loggers (uvicorn, sqlalchemy)
    are left as they are."""
    logger = logging.getLogger("jobsboard")
    level = logging.getLevelName((get_value("LOG_LEVEL") or "INFO").strip().upper())
    logger.setLevel(level if isinstance(level, int) else logging.INFO)
    if any(h.get_name() == _HANDLER_NAME for h in logger.handlers):
        return
    handler = logging.StreamHandler(sys.stderr)
    handler.set_name(_HANDLER_NAME)
    handler.setFormatter(logging.Formatter(FORMAT, datefmt="%Y-%m-%dT%H:%M:%S%z"))
    logger.addHandler(handler)
