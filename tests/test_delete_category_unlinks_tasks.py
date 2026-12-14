"""Task 006: category deletion (EC-20, EC-21).

TC-001 (EC-20): deleting a category with tasks returns 204 and an empty body.
TC-002 (EC-20): the deleted category disappears from GET /categories.
TC-003 (EC-20): all linked tasks remain, with category_id null and other fields unchanged.
TC-004 (EC-21): only tasks linked to the deleted category are unlinked.
TC-005 (EC-21): other categories remain unchanged.
TC-006 (EC-20, EC-21): uncategorized tasks remain unchanged.

The client fixture uses isolated SQLite with foreign keys enabled.
"""


def create_category(client, name, tc):
    response = client.post("/categories", json={"name": name})
    assert response.status_code == 201, f"{tc}: expected category creation status 201, got {response.status_code}: {response.text}"
    response = client.get("/categories")
    assert response.status_code == 200, f"{tc}: expected category listing status 200, got {response.status_code}: {response.text}"
    matches = [c for c in response.json() if c["name"] == name]
    assert len(matches) == 1, f"{tc}: expected one category named {name!r}, got {matches!r}"
    return matches[0]


def create_task(client, title, category_id, tc):
    response = client.post("/tasks", json={"title": title, "category_id": category_id})
    assert response.status_code == 201, f"{tc}: expected task creation status 201, got {response.status_code}: {response.text}"
    task = response.json()
    assert "id" in task, f"{tc}: expected created task to have an id, got {task!r}"
    expected = {"id": task["id"], "title": title, "completed": False, "category_id": category_id}
    assert task == expected, f"{tc}: expected created task {expected!r}, got {task!r}"
    return task


def tasks_by_id(client, tc):
    response = client.get("/tasks")
    assert response.status_code == 200, f"{tc}: expected task listing status 200, got {response.status_code}: {response.text}"
    return {t["id"]: t for t in response.json()}


def test_delete_category_with_tasks_returns_204_empty_body(client, db_engine):
    tc = "TC-001"
    with db_engine.connect() as connection:
        foreign_keys = connection.exec_driver_sql("PRAGMA foreign_keys").scalar()
    assert foreign_keys == 1, f"{tc}: expected SQLite foreign keys enabled, got {foreign_keys!r}"
    category = create_category(client, "Work", tc)
    create_task(client, "T1", category["id"], tc)
    create_task(client, "T2", category["id"], tc)

    response = client.delete(f"/categories/{category['id']}")

    assert response.status_code == 204, f"{tc}: expected deleting a category with tasks to return 204, got {response.status_code}: {response.text}"
    assert response.content == b"", f"{tc}: expected empty deletion response body, got {response.content!r}"


def test_delete_category_with_tasks_removes_category(client):
    tc = "TC-002"
    category = create_category(client, "Work", tc)
    create_task(client, "T1", category["id"], tc)
    create_task(client, "T2", category["id"], tc)

    client.delete(f"/categories/{category['id']}")
    response = client.get("/categories")

    assert response.status_code == 200, f"{tc}: expected category listing status 200, got {response.status_code}: {response.text}"
    actual = response.json()
    assert actual == [], f"{tc}: expected deleted category absent from GET /categories, got {actual!r}"


def test_delete_category_sets_tasks_category_to_null_and_keeps_other_fields(client):
    tc = "TC-003"
    category = create_category(client, "Work", tc)
    t1 = create_task(client, "T1", category["id"], tc)
    t2 = create_task(client, "T2", category["id"], tc)
    response = client.patch(f"/tasks/{t1['id']}", json={"completed": True})
    assert response.status_code == 200, f"{tc}: expected completion setup status 200, got {response.status_code}: {response.text}"
    before = tasks_by_id(client, tc)
    expected_before = {
        t1["id"]: {**t1, "completed": True},
        t2["id"]: t2,
    }
    assert before == expected_before, f"{tc}: expected both tasks linked before deletion with distinct completion states {expected_before!r}, got {before!r}"

    client.delete(f"/categories/{category['id']}")
    actual = tasks_by_id(client, tc)

    expected = {task_id: {**task, "category_id": None} for task_id, task in before.items()}
    assert actual == expected, f"{tc}: expected both tasks retained with category_id null and all other fields unchanged {expected!r}, got {actual!r}"


def test_delete_category_unlinks_only_its_own_tasks(client):
    tc = "TC-004"
    c1 = create_category(client, "C1", tc)
    c2 = create_category(client, "C2", tc)
    t1 = create_task(client, "T1", c1["id"], tc)
    t2 = create_task(client, "T2", c2["id"], tc)
    before = tasks_by_id(client, tc)
    expected_before = {t1["id"]: t1, t2["id"]: t2}
    assert before == expected_before, f"{tc}: expected tasks linked to their respective categories {expected_before!r}, got {before!r}"

    client.delete(f"/categories/{c1['id']}")
    actual = tasks_by_id(client, tc)

    expected = {t1["id"]: {**t1, "category_id": None}, t2["id"]: t2}
    assert actual == expected, f"{tc}: expected only T1 unlinked and T2 unchanged in C2 {expected!r}, got {actual!r}"


def test_delete_category_keeps_other_categories(client):
    tc = "TC-005"
    c1 = create_category(client, "C1", tc)
    c2 = create_category(client, "C2", tc)
    create_task(client, "T1", c1["id"], tc)
    create_task(client, "T2", c2["id"], tc)

    client.delete(f"/categories/{c1['id']}")
    response = client.get("/categories")

    assert response.status_code == 200, f"{tc}: expected category listing status 200, got {response.status_code}: {response.text}"
    actual = response.json()
    assert actual == [c2], f"{tc}: expected only unchanged C2 {[c2]!r}, got {actual!r}"


def test_delete_category_leaves_uncategorized_task_unchanged(client):
    tc = "TC-006"
    category = create_category(client, "Work", tc)
    create_task(client, "T1", category["id"], tc)
    plain = create_task(client, "Plain", None, tc)

    client.delete(f"/categories/{category['id']}")
    actual = tasks_by_id(client, tc).get(plain["id"])

    assert actual == plain, f"{tc}: expected uncategorized task unchanged {plain!r}, got {actual!r}"
