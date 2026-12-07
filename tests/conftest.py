import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import app.main as application
from app.db.base import BaseBD
from app.db.session import get_db
from app.api.routes.categories import categories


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


@pytest.fixture
def check():
    """Assertion helper reporting case, expected and actual."""

    def _check(case, expected, actual):
        assert actual == expected, f"{case}: expected {expected!r}, actual {actual!r}"

    return _check


@pytest.fixture
def client(monkeypatch):
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    sessions = sessionmaker(bind=engine)

    def override_db():
        with sessions() as session:
            yield session

    monkeypatch.setattr(application, "engine", engine)
    application.app.dependency_overrides[get_db] = override_db
    categories.clear()
    try:
        with TestClient(application.app, raise_server_exceptions=False) as client:
            yield client
    finally:
        application.app.dependency_overrides.clear()
        categories.clear()
        BaseBD.metadata.drop_all(engine)
        engine.dispose()
