"""Task 003: PATCH /tasks/{task_id} returns the updated task, 404 for a missing task (EC-08, EC-09, EC-13, EC-15, EC-24)."""
from uuid import uuid4

from factory_check import check

TASK_KEYS = {"id", "title", "completed", "category_id"}


def create_category(client, name):
    client.post("/categories", json={"name": name})
    return next(c for c in client.get("/categories").json() if c["name"] == name)


def create_task(client, title="A", category_id=None):
    return client.post("/tasks", json={"title": title, "category_id": category_id}).json()


def listed(client, task_id):
    return next((t for t in client.get("/tasks").json() if t.get("id") == task_id), None)


# TC-001 (EC-08): PATCH {completed:true} on a task with category C -> 200, T with completed true, category_id C.id.
def test_patch_completed_returns_updated_task_keeping_category(client):
    category = create_category(client, "Work")
    task = create_task(client, "A", category["id"])
    response = client.patch(f"/tasks/{task['id']}", json={"completed": True})
    check("TC-001 PATCH /tasks/{id} {completed:true} status", 200, response.status_code)
    check(
        "TC-001 PATCH {completed:true} body must be T with completed true and unchanged category_id",
        {"id": task["id"], "title": "A", "completed": True, "category_id": category["id"]},
        response.json(),
    )


# TC-002 (EC-08): the completed change is persisted and visible in GET /tasks.
def test_patch_completed_is_persisted(client):
    category = create_category(client, "Work")
    task = create_task(client, "A", category["id"])
    client.patch(f"/tasks/{task['id']}", json={"completed": True})
    check(
        "TC-002 after PATCH {completed:true} GET /tasks must show completed true and unchanged category_id",
        {"id": task["id"], "title": "A", "completed": True, "category_id": category["id"]},
        listed(client, task["id"]),
    )


# TC-003 (EC-08, contract: false is a value, not "absent"): PATCH {completed:false} after true sets it back to false.
def test_patch_completed_false_sets_false(client):
    task = create_task(client, "A")
    client.patch(f"/tasks/{task['id']}", json={"completed": True})
    response = client.patch(f"/tasks/{task['id']}", json={"completed": False})
    check("TC-003 PATCH {completed:false} status", 200, response.status_code)
    check(
        "TC-003 PATCH {completed:false} body must have completed false",
        {"id": task["id"], "title": "A", "completed": False, "category_id": None},
        response.json(),
    )
    check("TC-003 GET /tasks must show completed false after PATCH {completed:false}", False, (listed(client, task["id"]) or {}).get("completed"))


# TC-004 (EC-09): PATCH {title:"B"} -> 200, title B, other fields unchanged.
def test_patch_title_returns_updated_task(client):
    category = create_category(client, "Work")
    task = create_task(client, "A", category["id"])
    response = client.patch(f"/tasks/{task['id']}", json={"title": "B"})
    check("TC-004 PATCH /tasks/{id} {title:B} status", 200, response.status_code)
    check(
        "TC-004 PATCH {title:B} body must be T with title B, completed false and unchanged category_id",
        {"id": task["id"], "title": "B", "completed": False, "category_id": category["id"]},
        response.json(),
    )


# TC-005 (EC-09): the title change is persisted; completed=true set earlier is not reset.
def test_patch_title_is_persisted_and_keeps_completed(client):
    task = create_task(client, "A")
    client.patch(f"/tasks/{task['id']}", json={"completed": True})
    response = client.patch(f"/tasks/{task['id']}", json={"title": "B"})
    expected = {"id": task["id"], "title": "B", "completed": True, "category_id": None}
    check("TC-005 PATCH {title:B} body must keep completed true", expected, response.json())
    check("TC-005 GET /tasks after PATCH {title:B} must show title B, completed true", expected, listed(client, task["id"]))


# TC-006 (EC-09): PATCH on one task does not change other tasks.
def test_patch_changes_only_target_task(client):
    target = create_task(client, "A")
    other = create_task(client, "Other")
    client.patch(f"/tasks/{target['id']}", json={"title": "B", "completed": True})
    check("TC-006 PATCH of one task must not change another task", other, listed(client, other["id"]))
    check(
        "TC-006 PATCH must update the target task",
        {"id": target["id"], "title": "B", "completed": True, "category_id": None},
        listed(client, target["id"]),
    )


# TC-007 (EC-13): PATCH {} -> 200, body equals T unchanged; GET /tasks unchanged.
def test_patch_empty_body_returns_unchanged_task(client):
    category = create_category(client, "Work")
    task = create_task(client, "A", category["id"])
    response = client.patch(f"/tasks/{task['id']}", json={})
    check("TC-007 PATCH /tasks/{id} {} status", 200, response.status_code)
    check("TC-007 PATCH {} body must equal T unchanged", task, response.json())
    check("TC-007 GET /tasks after PATCH {} must show T unchanged", task, listed(client, task["id"]))


# TC-008 (EC-24): PATCH {title:null, completed:null} -> 200, T unchanged.
def test_patch_null_fields_returns_unchanged_task(client):
    category = create_category(client, "Work")
    task = create_task(client, "A", category["id"])
    client.patch(f"/tasks/{task['id']}", json={"completed": True})
    before = listed(client, task["id"])
    response = client.patch(f"/tasks/{task['id']}", json={"title": None, "completed": None})
    check("TC-008 PATCH {title:null, completed:null} status", 200, response.status_code)
    check(
        "TC-008 PATCH {title:null, completed:null} body must equal T unchanged (title A, completed true, category C)",
        {"id": task["id"], "title": "A", "completed": True, "category_id": category["id"]},
        response.json(),
    )
    check("TC-008 GET /tasks after null PATCH must show T unchanged", before, listed(client, task["id"]))


# TC-009 (EC-15): PATCH /tasks/missing {completed:true} -> 404 Task not found.
def test_patch_missing_task_is_404(client):
    response = client.patch("/tasks/missing", json={"completed": True})
    check("TC-009 PATCH /tasks/missing {completed:true} status", 404, response.status_code)
    check("TC-009 PATCH /tasks/missing body", {"detail": "Task not found"}, response.json())


# TC-010 (EC-15): PATCH /tasks/missing {category_id:"missing"} -> 404 Task not found (task check comes first).
def test_patch_missing_task_with_missing_category_is_task_404(client):
    response = client.patch("/tasks/missing", json={"category_id": "missing"})
    check("TC-010 PATCH /tasks/missing {category_id:'missing'} status", 404, response.status_code)
    check("TC-010 PATCH /tasks/missing {category_id:'missing'} body must be Task not found", {"detail": "Task not found"}, response.json())


# TC-011 (EC-15): unknown UUID while other tasks exist -> 404, existing tasks unchanged.
def test_patch_unknown_uuid_task_is_404_and_changes_nothing(client):
    task = create_task(client, "A")
    response = client.patch(f"/tasks/{uuid4()}", json={"title": "B", "completed": True})
    check("TC-011 PATCH /tasks/<unknown uuid> status", 404, response.status_code)
    check("TC-011 PATCH /tasks/<unknown uuid> body", {"detail": "Task not found"}, response.json())
    check("TC-011 existing tasks unchanged after 404", [task], client.get("/tasks").json())


# TC-012 (AC: PATCH response has exactly keys id, title, completed, category_id).
def test_patch_response_has_exactly_task_keys(client):
    task = create_task(client, "A")
    response = client.patch(f"/tasks/{task['id']}", json={"completed": True})
    body = response.json()
    check("TC-012 PATCH response keys must be exactly id,title,completed,category_id", TASK_KEYS, set(body) if isinstance(body, dict) else body)
