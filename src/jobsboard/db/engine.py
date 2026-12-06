"""Engine and transactions. The engine is created on first use, not at import."""
from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from functools import lru_cache

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker

from jobsboard.settings import get_settings


@lru_cache(maxsize=1)
def get_engine() -> Engine:
    # Every session runs in UTC, so timestamps read back (and the API's ISO strings) do not
    # depend on the database server's TimeZone setting. The Docker image defaults to UTC; a
    # PostgreSQL installed on a laptop usually takes the machine's zone.
    return create_engine(
        get_settings().database_url,
        pool_pre_ping=True,
        connect_args={"options": "-c timezone=UTC"},
    )


@lru_cache(maxsize=1)
def _session_factory() -> sessionmaker[Session]:
    return sessionmaker(bind=get_engine(), expire_on_commit=False)


@contextmanager
def transaction() -> Iterator[Session]:
    """One unit of work: commit if the block finishes, roll back if it raises."""
    with _session_factory()() as session, session.begin():
        yield session
