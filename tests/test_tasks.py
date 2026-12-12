from uuid import UUID

import pytest


def test_tasks_start_empty(client):
    response = client.get("/tasks")
    assert response.status_code == 200
    assert response.json() == []


def test_create_and_list_task(client):
    response = client.post("/tasks", json={"title": "Portfolio"})
    assert response.status_code == 201
    task = response.json()
    assert str(UUID(task["id"])) == task["id"]
    assert task == {"id": task["id"], "title": "Portfolio", "completed": False, "category_id": None}
    assert client.get("/tasks").json() == [task]


def test_task_title_is_required(client):
    assert client.post("/tasks", json={}).status_code == 422


# PATCH variant replaced by tests/test_patch_task.py (task 003); DELETE is task 005.
@pytest.mark.parametrize("method", ["delete"])
def test_existing_task_lookup_failure_is_preserved(client, method):
    # The original lookup passes a SQL expression to Session.get(). Fix separately.
    task = client.post("/tasks", json={"title": "Portfolio"}).json()
    kwargs = {"json": {"completed": True}} if method == "patch" else {}
    response = getattr(client, method)(f"/tasks/{task['id']}", **kwargs)
    assert response.status_code == 500
    assert client.get("/tasks").json() == [task]
