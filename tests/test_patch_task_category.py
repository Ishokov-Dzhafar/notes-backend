"""Task 004: PATCH /tasks/{task_id} assigns, replaces and clears the task category (EC-10, EC-11, EC-12, EC-14, EC-16, EC-23)."""
from factory_check import check


def create_category(client, name):
    client.post("/categories", json={"name": name})
    return next(c for c in client.get("/categories").json() if c["name"] == name)


def create_task(client, title="A", category_id=None):
    return client.post("/tasks", json={"title": title, "category_id": category_id}).json()


def listed(client, task_id):
    return next((t for t in client.get("/tasks").json() if t.get("id") == task_id), None)


def category_ids(client):
    return {c["id"] for c in client.get("/categories").json()}


# TC-001 (EC-10): task without category; PATCH {category_id: C.id} -> 200, body has category_id C.id.
def test_patch_assigns_category(client):
    category = create_category(client, "Work")
    task = create_task(client, "A")
    response = client.patch(f"/tasks/{task['id']}", json={"category_id": category["id"]})
    check("TC-001 PATCH {category_id: C.id} on task without category: status", 200, response.status_code)
    check(
        "TC-001 PATCH {category_id: C.id} body must be T with category_id C.id, other fields unchanged",
        {"id": task["id"], "title": "A", "completed": False, "category_id": category["id"]},
        response.json(),
    )


# TC-002 (EC-10): the assigned category is persisted and visible in GET /tasks.
def test_patch_assigned_category_is_persisted(client):
    category = create_category(client, "Work")
    task = create_task(client, "A")
    client.patch(f"/tasks/{task['id']}", json={"category_id": category["id"]})
    check(
        "TC-002 GET /tasks after PATCH {category_id: C.id} must show category_id C.id",
        {"id": task["id"], "title": "A", "completed": False, "category_id": category["id"]},
        listed(client, task["id"]),
    )


# TC-003 (EC-11): task with C1; PATCH {category_id: C2.id} -> 200, category_id C2.id, persisted.
def test_patch_replaces_category(client):
    first = create_category(client, "Work")
    second = create_category(client, "Home")
    task = create_task(client, "A", first["id"])
    response = client.patch(f"/tasks/{task['id']}", json={"category_id": second["id"]})
    expected = {"id": task["id"], "title": "A", "completed": False, "category_id": second["id"]}
    check("TC-003 PATCH {category_id: C2.id} on task with C1: status", 200, response.status_code)
    check("TC-003 PATCH {category_id: C2.id} body must have category_id C2.id", expected, response.json())
    check("TC-003 GET /tasks after replacing category must show category_id C2.id", expected, listed(client, task["id"]))


# TC-004 (EC-11): after replacing the category both C1 and C2 remain in GET /categories.
def test_patch_replace_keeps_both_categories(client):
    first = create_category(client, "Work")
    second = create_category(client, "Home")
    task = create_task(client, "A", first["id"])
    client.patch(f"/tasks/{task['id']}", json={"category_id": second["id"]})
    check("TC-004 GET /categories after replacing task category must still contain C1 and C2", {first["id"], second["id"]}, category_ids(client))


# TC-005 (EC-12): task with C; PATCH {category_id: null} -> 200, category_id null, persisted.
def test_patch_null_clears_category(client):
    category = create_category(client, "Work")
    task = create_task(client, "A", category["id"])
    response = client.patch(f"/tasks/{task['id']}", json={"category_id": None})
    expected = {"id": task["id"], "title": "A", "completed": False, "category_id": None}
    check("TC-005 PATCH {category_id: null} on task with C: status", 200, response.status_code)
    check("TC-005 PATCH {category_id: null} body must have category_id null", expected, response.json())
    check("TC-005 GET /tasks after PATCH {category_id: null} must show category_id null", expected, listed(client, task["id"]))


# TC-006 (EC-12): clearing the category keeps C in GET /categories.
def test_patch_null_keeps_category_listed(client):
    category = create_category(client, "Work")
    task = create_task(client, "A", category["id"])
    client.patch(f"/tasks/{task['id']}", json={"category_id": None})
    check("TC-006 GET /categories after clearing task category must still contain C", {category["id"]}, category_ids(client))


# TC-007 (contract: category_id with other fields): PATCH {title, completed, category_id} changes all of them.
def test_patch_category_together_with_other_fields(client):
    category = create_category(client, "Work")
    task = create_task(client, "A")
    response = client.patch(f"/tasks/{task['id']}", json={"title": "B", "completed": True, "category_id": category["id"]})
    expected = {"id": task["id"], "title": "B", "completed": True, "category_id": category["id"]}
    check("TC-007 PATCH {title:B, completed:true, category_id:C.id} status", 200, response.status_code)
    check("TC-007 PATCH with all fields body must reflect all changes", expected, response.json())
    check("TC-007 GET /tasks must reflect all changes", expected, listed(client, task["id"]))


# TC-008 (EC-14): PATCH {title:B, category_id:"missing"} -> 404 Category not found.
def test_patch_missing_category_is_404(client):
    task = create_task(client, "A")
    response = client.patch(f"/tasks/{task['id']}", json={"title": "B", "category_id": "missing"})
    check("TC-008 PATCH {title:B, category_id:'missing'} status", 404, response.status_code)
    check("TC-008 PATCH {title:B, category_id:'missing'} body must be Category not found", {"detail": "Category not found"}, response.json())


# TC-009 (EC-14): after the 404 neither title nor category_id of T changed.
def test_patch_missing_category_changes_nothing(client):
    category = create_category(client, "Work")
    task = create_task(client, "A", category["id"])
    client.patch(f"/tasks/{task['id']}", json={"title": "B", "completed": True, "category_id": "missing"})
    check("TC-009 GET /tasks after PATCH with missing category must show T unchanged (title, completed, category_id)", task, listed(client, task["id"]))


# TC-010 (EC-23): category C deleted; PATCH {category_id: C.id} -> 404 Category not found, T unchanged.
def test_patch_deleted_category_is_404_and_changes_nothing(client):
    kept = create_category(client, "Home")
    deleted = create_category(client, "Work")
    task = create_task(client, "A", kept["id"])
    client.delete(f"/categories/{deleted['id']}")
    response = client.patch(f"/tasks/{task['id']}", json={"title": "B", "category_id": deleted["id"]})
    check("TC-010 PATCH {category_id: deleted C.id} status", 404, response.status_code)
    check("TC-010 PATCH {category_id: deleted C.id} body must be Category not found", {"detail": "Category not found"}, response.json())
    check("TC-010 GET /tasks after PATCH with deleted category must show T unchanged", task, listed(client, task["id"]))


# TC-011 (EC-16): PATCH {category_id: 123} -> 422 in FastAPI validation format.
def test_patch_non_string_category_is_422(client):
    task = create_task(client, "A")
    response = client.patch(f"/tasks/{task['id']}", json={"category_id": 123})
    check("TC-011 PATCH {category_id: 123} status", 422, response.status_code)
    body = response.json()
    check("TC-011 PATCH {category_id: 123} body must be FastAPI validation error {detail: [...]}", list, type(body.get("detail")) if isinstance(body, dict) else body)


# TC-012 (EC-16): after the 422 T is unchanged.
def test_patch_non_string_category_changes_nothing(client):
    category = create_category(client, "Work")
    task = create_task(client, "A", category["id"])
    client.patch(f"/tasks/{task['id']}", json={"title": "B", "category_id": 123})
    check("TC-012 GET /tasks after PATCH {category_id: 123} must show T unchanged", task, listed(client, task["id"]))


# TC-013 (AC check order: body validation before task existence): PATCH /tasks/missing {category_id: 123} -> 422.
def test_patch_validation_precedes_task_lookup(client):
    response = client.patch("/tasks/missing", json={"category_id": 123})
    check("TC-013 PATCH /tasks/missing {category_id: 123} must be 422 (validation before Task not found)", 422, response.status_code)
