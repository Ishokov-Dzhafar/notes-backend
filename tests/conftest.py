import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import app.main as application
from app.db.base import BaseBD
from app.db.session import get_db


def pytest_addoption(parser):
    parser.addoption("--postgres", action="store_true", help="Run PostgreSQL integration tests")


def pytest_configure(config):
    config.addinivalue_line("markers", "postgres: requires a dedicated PostgreSQL test database")
    if config.getoption("--postgres") and not os.environ.get("TEST_DATABASE_URL"):
        raise pytest.UsageError("--postgres requires TEST_DATABASE_URL for a dedicated test database")


def pytest_collection_modifyitems(config, items):
    if not config.getoption("--postgres"):
        skip = pytest.mark.skip(reason="Use --postgres and TEST_DATABASE_URL to run PostgreSQL tests")
        for item in items:
            if "postgres" in item.keywords:
                item.add_marker(skip)


def make_sqlite_engine():
    """Isolated in-memory SQLite engine with foreign keys enforced."""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    @event.listens_for(engine, "connect")
    def enable_foreign_keys(dbapi_connection, _):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    return engine


def use_engine(engine):
    """Route the app's DB sessions to the given engine."""
    sessions = sessionmaker(bind=engine)

    def override_db():
        with sessions() as session:
            yield session

    application.app.dependency_overrides[get_db] = override_db


@pytest.fixture
def db_engine():
    engine = make_sqlite_engine()
    try:
        yield engine
    finally:
        BaseBD.metadata.drop_all(engine)
        engine.dispose()


@pytest.fixture
def client(monkeypatch, db_engine):
    monkeypatch.setattr(application, "engine", db_engine)
    use_engine(db_engine)
    try:
        with TestClient(application.app, raise_server_exceptions=False) as client:
            yield client
    finally:
        application.app.dependency_overrides.clear()
