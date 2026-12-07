import os
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, inspect, select, text
from sqlalchemy.engine import make_url
from sqlalchemy.orm import sessionmaker

import app.db.session as database
import app.main as application
from app.models.task import TaskORM


pytestmark = pytest.mark.postgres


@pytest.fixture
def postgres_client(monkeypatch):
    url = make_url(os.environ["TEST_DATABASE_URL"])
    if url.drivername != "postgresql+psycopg":
        pytest.fail("TEST_DATABASE_URL must use postgresql+psycopg")

    schema = f"notes_test_{uuid4().hex}"
    admin_engine = create_engine(url)
    engine = create_engine(url, connect_args={"options": f"-csearch_path={schema}"})
    schema_created = False
    try:
        with admin_engine.begin() as connection:
            connection.execute(text(f'CREATE SCHEMA "{schema}"'))
        schema_created = True
        monkeypatch.setattr(application, "engine", engine)
        monkeypatch.setattr(database, "session_local", sessionmaker(bind=engine))
        # Run the actual lifespan and get_db dependency against PostgreSQL.
        with TestClient(application.app) as client:
            yield client, engine, schema
    finally:
        engine.dispose()
        try:
            if schema_created:
                with admin_engine.begin() as connection:
                    connection.execute(text(f'DROP SCHEMA "{schema}" CASCADE'))
        finally:
            admin_engine.dispose()


def test_postgres_startup_and_committed_task(postgres_client):
    client, engine, schema = postgres_client
    assert inspect(engine).has_table("tasks", schema=schema)
    assert client.get("/tasks").json() == []

    response = client.post("/tasks", json={"title": "PostgreSQL integration"})
    assert response.status_code == 201
    task = response.json()
    assert str(UUID(task["id"])) == task["id"]
    assert task == {
        "id": task["id"],
        "title": "PostgreSQL integration",
        "completed": False,
        "category_id": None,
    }

    # A separate connection must see the commit made by the request session.
    with engine.connect() as connection:
        row = connection.execute(select(TaskORM.__table__)).mappings().one()
        assert dict(row) == task

    response = client.get("/tasks")
    assert response.status_code == 200
    assert response.json() == [task]
