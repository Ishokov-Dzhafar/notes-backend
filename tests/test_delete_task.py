"""Task 005: DELETE /tasks/{task_id} -> 204 for an existing task (category kept), 404 for a missing task (EC-17, EC-18, EC-19)."""
from uuid import uuid4

from factory_check import check

NOT_FOUND = {"detail": "Task not found"}


def create_category(client, name):
    client.post("/categories", json={"name": name})
    return next(c for c in client.get("/categories").json() if c["name"] == name)


def create_task(client, title="A", category_id=None):
    return client.post("/tasks", json={"title": title, "category_id": category_id}).json()


def task_ids(client):
    return sorted(t.get("id") for t in client.get("/tasks").json())


# TC-001 (EC-17): DELETE an existing task with category C -> 204 with an empty body.
def test_delete_existing_task_returns_204_empty_body(client):
    category = create_category(client, "Work")
    task = create_task(client, "A", category["id"])
    response = client.delete(f"/tasks/{task['id']}")
    check("TC-001 DELETE /tasks/{existing id} status", 204, response.status_code)
    check("TC-001 DELETE /tasks/{existing id} body must be empty", b"", response.content)


# TC-002 (EC-17): after DELETE the task is gone from GET /tasks, other tasks remain.
def test_delete_existing_task_removes_only_that_task(client):
    category = create_category(client, "Work")
    task = create_task(client, "A", category["id"])
    other = create_task(client, "B", category["id"])
    client.delete(f"/tasks/{task['id']}")
    check(
        "TC-002 after DELETE /tasks/{T.id} GET /tasks must contain only the other task",
        [other["id"]],
        task_ids(client),
    )


# TC-003 (EC-17): deleting a task keeps its category in GET /categories.
def test_delete_task_keeps_its_category(client):
    category = create_category(client, "Work")
    task = create_task(client, "A", category["id"])
    response = client.delete(f"/tasks/{task['id']}")
    check("TC-003 DELETE /tasks/{T.id} of task with category status", 204, response.status_code)
    check(
        "TC-003 after DELETE /tasks/{T.id} its category C must still be in GET /categories",
        [category],
        client.get("/categories").json(),
    )


# TC-004 (EC-17, contract "category if any"): deleting a task without a category -> 204, task gone.
def test_delete_task_without_category(client):
    task = create_task(client, "A")
    response = client.delete(f"/tasks/{task['id']}")
    check("TC-004 DELETE /tasks/{id} of task without category status", 204, response.status_code)
    check("TC-004 after DELETE GET /tasks must be empty", [], client.get("/tasks").json())


# TC-005 (EC-18): DELETE /tasks/missing -> 404 {"detail": "Task not found"}.
def test_delete_missing_task_returns_404(client):
    response = client.delete("/tasks/missing")
    check("TC-005 DELETE /tasks/missing status", 404, response.status_code)
    check("TC-005 DELETE /tasks/missing body", NOT_FOUND, response.json())


# TC-006 (EC-18): DELETE of an unknown UUID with other tasks present -> 404, existing tasks untouched.
def test_delete_unknown_uuid_returns_404_and_keeps_tasks(client):
    task = create_task(client, "A")
    response = client.delete(f"/tasks/{uuid4()}")
    check("TC-006 DELETE /tasks/{unknown uuid} status", 404, response.status_code)
    check("TC-006 DELETE /tasks/{unknown uuid} body", NOT_FOUND, response.json())
    check("TC-006 GET /tasks must be unchanged after DELETE of unknown id", [task], client.get("/tasks").json())


# TC-007 (EC-19): DELETE twice -> first 204, second 404 {"detail": "Task not found"}.
def test_delete_task_twice(client):
    task = create_task(client, "A")
    first = client.delete(f"/tasks/{task['id']}")
    second = client.delete(f"/tasks/{task['id']}")
    check("TC-007 first DELETE /tasks/{T.id} status", 204, first.status_code)
    check("TC-007 second DELETE /tasks/{T.id} status", 404, second.status_code)
    check("TC-007 second DELETE /tasks/{T.id} body", NOT_FOUND, second.json())
