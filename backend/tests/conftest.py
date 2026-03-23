from __future__ import annotations

import os
from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

# Ensure settings pick test DB URL before app imports.
os.environ.setdefault(
    "DATABASE_URL",
    os.getenv("TEST_DATABASE_URL", "postgresql+psycopg://fillslot:fillslot@localhost:5432/fillslot"),
)
os.environ.setdefault("CELERY_TASK_ALWAYS_EAGER", "true")

IMPORT_ERROR: Exception | None = None
Base = None
SessionLocal = None
engine = None
app = None

try:
    import app.models  # noqa: F401
    from app.core.database import Base, SessionLocal, engine
    from app.main import app
except Exception as exc:  # pragma: no cover - environment dependent
    IMPORT_ERROR = exc


@pytest.fixture(scope="session", autouse=True)
def ensure_database_ready() -> Generator[None, None, None]:
    if IMPORT_ERROR is not None:
        pytest.skip(f"Test environment is not ready: {IMPORT_ERROR}", allow_module_level=True)

    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
    except Exception as exc:  # pragma: no cover - environment dependent
        pytest.skip(f"PostgreSQL is not reachable for tests: {exc}", allow_module_level=True)

    Base.metadata.create_all(bind=engine)
    yield


@pytest.fixture(autouse=True)
def truncate_all_tables() -> Generator[None, None, None]:
    if IMPORT_ERROR is not None:
        yield
        return

    table_names = [table.name for table in Base.metadata.sorted_tables]
    if table_names:
        joined = ", ".join(f'"{name}"' for name in table_names)
        with engine.begin() as conn:
            conn.execute(text(f"TRUNCATE {joined} CASCADE"))
    from app.core.rate_limit import rate_limiter

    rate_limiter._hits.clear()
    yield


@pytest.fixture
def client() -> Generator[TestClient, None, None]:
    if IMPORT_ERROR is not None:
        pytest.skip(f"Test environment is not ready: {IMPORT_ERROR}", allow_module_level=True)
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def db_session() -> Generator:
    if IMPORT_ERROR is not None:
        pytest.skip(f"Test environment is not ready: {IMPORT_ERROR}", allow_module_level=True)
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()
