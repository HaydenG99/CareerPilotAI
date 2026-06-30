"""Database engine, session factory, and FastAPI dependency.

Uses SQLAlchemy 2.0 style with a declarative ``Base``. SQLite is the default
backend; swapping ``database_url`` to Postgres requires no code changes, which
keeps the door open for a future hosted SaaS deployment.
"""

from __future__ import annotations

from collections.abc import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.config import get_settings

settings = get_settings()

# ``check_same_thread`` only applies to SQLite; it allows the connection to be
# shared across FastAPI's threadpool workers.
_connect_args = (
    {"check_same_thread": False}
    if settings.database_url.startswith("sqlite")
    else {}
)

engine = create_engine(
    settings.database_url,
    connect_args=_connect_args,
    echo=settings.debug and settings.environment == "development",
    future=True,
)

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


class Base(DeclarativeBase):
    """Declarative base shared by all ORM models."""


def get_db() -> Iterator[Session]:
    """Yield a database session and ensure it is closed afterwards.

    Designed for use as a FastAPI dependency (``Depends(get_db)``).
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """Create all tables. Import models for side effects before ``create_all``."""
    # Imported here (not at module top) to avoid circular imports while still
    # registering every model on the shared metadata.
    from app import models  # noqa: F401

    settings.data_dir.mkdir(parents=True, exist_ok=True)
    settings.exports_dir.mkdir(parents=True, exist_ok=True)
    Base.metadata.create_all(bind=engine)
