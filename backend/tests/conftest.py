"""Shared pytest fixtures.

Each test runs against an isolated in-memory SQLite database so the suite is
fast, hermetic, and order-independent.
"""

from __future__ import annotations

import json
from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import create_app

EXAMPLE_RESUME = (
    Path(__file__).resolve().parents[2] / "data" / "master_resume.example.json"
)


@pytest.fixture
def db_session() -> Iterator[Session]:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client(db_session: Session) -> Iterator[TestClient]:
    app = create_app()

    def override_get_db() -> Iterator[Session]:
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def example_resume_payload() -> dict:
    return json.loads(EXAMPLE_RESUME.read_text(encoding="utf-8"))


@pytest.fixture
def sample_job() -> str:
    return (
        "Senior Backend Engineer at DataForge. Responsibilities: build scalable "
        "Python services with FastAPI, design PostgreSQL schemas, and deploy on "
        "AWS using Docker. Requirements: strong Python, SQL, REST API design, and "
        "experience with containerized microservices. Communication skills a plus."
    )
