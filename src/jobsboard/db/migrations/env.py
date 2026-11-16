"""Alembic environment. The database URL comes from `jobsboard.settings` (JOBSBOARD_DATABASE_URL
or `.env`), never from alembic.ini, so the app, the tests and migrations share one setting."""
from __future__ import annotations

from logging.config import fileConfig

from alembic import context
from sqlalchemy import create_engine, pool

import jobsboard.auth.models
import jobsboard.db.documents  # noqa: F401  (registers the S-8 documents table)
import jobsboard.db.postings  # noqa: F401  (registers the S-6 posting tables)
import jobsboard.db.scores  # noqa: F401  (registers the S-4 scores table)
import jobsboard.orchestrator.models  # noqa: F401  (registers the Conductor tables)
import jobsboard.storage_alerts  # noqa: F401  (registers the storage_alerts table)
from jobsboard.db.models import Base
from jobsboard.settings import get_settings

config = context.config

# The test bootstrap runs migrations in-process and keeps pytest's logging untouched.
if config.config_file_name is not None and config.attributes.get("configure_logger", True):
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """Emit SQL to stdout instead of connecting (`alembic upgrade head --sql`)."""
    context.configure(
        url=get_settings().database_url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    engine = create_engine(get_settings().database_url, poolclass=pool.NullPool)
    with engine.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
