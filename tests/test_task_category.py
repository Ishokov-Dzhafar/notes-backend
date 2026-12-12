"""Task 002: a task is created with an optional category (EC-01..EC-06, EC-22, EC-23 POST part)."""
from uuid import UUID, uuid4

from sqlalchemy import inspect, text

from factory_check import check

TASK_KEYS = {"id", "title", "completed", "category_id"}


def is_uuid_string(value):
    try:
        return isinstance(value, str) and str(UUID(value)) == value
    except ValueError:
        return False


def create_category(client, name):
    client.post("/categories", json={"name": name})
    return next(c for c in client.get("/categories").json() if c["name"] == name)


def tasks_by_id(client):
    return {t["id"]: t for t in client.get("/tasks").json()}


# TC-001 (EC-01): POST /tasks without category_id -> 201, task without category.
def test_create_task_without_category_field(client):
    response = client.post("/tasks", json={"title": "A"})
    check("TC-001 POST /tasks {title} status", 201, response.status_code)
    body = response.json()
    check("TC-001 POST /tasks response has exactly keys id,title,completed,category_id", TASK_KEYS, set(body))
    check("TC-001 task id is a UUID string", True, is_uuid_string(body.get("id")))
    check(
        "TC-001 POST /tasks {title:A} body must be {id, title:A, completed:false, category_id:null}",
        {"id": body.get("id"), "title": "A", "completed": False, "category_id": None},
        body,
    )


# TC-002 (EC-01, AC keys): GET /tasks lists the task with category_id null and exactly 4 keys.
def test_list_task_without_category_has_null_category_id(client):
    created = client.post("/tasks", json={"title": "A"}).json()
    response = client.get("/tasks")
    check("TC-002 GET /tasks status", 200, response.status_code)
    check(
        "TC-002 GET /tasks must list the task with category_id null",
        [{"id": created.get("id"), "title": "A", "completed": False, "category_id": None}],
        response.json(),
    )


# TC-003 (EC-02): POST /tasks with category_id null -> 201, category_id null.
def test_create_task_with_null_category(client):
    response = client.post("/tasks", json={"title": "A", "category_id": None})
    check("TC-003 POST /tasks {category_id:null} status", 201, response.status_code)
    body = response.json()
    check(
        "TC-003 POST /tasks {title:A, category_id:null} body must have category_id null",
        {"id": body.get("id"), "title": "A", "completed": False, "category_id": None},
        body,
    )


# TC-004 (EC-03): POST /tasks with an existing category id -> 201, category_id equals it.
def test_create_task_with_existing_category(client):
    category = create_category(client, "Work")
    response = client.post("/tasks", json={"title": "A", "category_id": category["id"]})
    check("TC-004 POST /tasks with existing category_id status", 201, response.status_code)
    body = response.json()
    check("TC-004 response has exactly keys id,title,completed,category_id", TASK_KEYS, set(body))
    check(
        "TC-004 POST /tasks body must carry category_id equal to the category id",
        {"id": body.get("id"), "title": "A", "completed": False, "category_id": category["id"]},
        body,
    )


# TC-005 (EC-03): GET /tasks returns the created task with category_id C.id.
def test_list_task_with_category(client):
    category = create_category(client, "Work")
    created = client.post("/tasks", json={"title": "A", "category_id": category["id"]}).json()
    check(
        "TC-005 GET /tasks must list the task with category_id equal to the category id",
        [{"id": created.get("id"), "title": "A", "completed": False, "category_id": category["id"]}],
        client.get("/tasks").json(),
    )


# TC-006 (EC-03): with two categories, the task gets the requested one (not just any).
def test_create_task_uses_requested_category_among_several(client):
    first = create_category(client, "Work")
    second = create_category(client, "Home")
    created = client.post("/tasks", json={"title": "A", "category_id": second["id"]}).json()
    check("TC-006 POST /tasks category_id must be the requested (second) category", second["id"], created.get("category_id"))
    check(
        "TC-006 GET /tasks category_id must be the requested (second) category",
        second["id"],
        tasks_by_id(client).get(created.get("id"), {}).get("category_id"),
    )
    check("TC-006 sanity: categories are distinct", True, first["id"] != second["id"])


# TC-007 (EC-04): unknown category_id -> 404 Category not found, no task created.
def test_create_task_with_missing_category_is_404(client):
    response = client.post("/tasks", json={"title": "A", "category_id": "missing"})
    check("TC-007 POST /tasks {category_id:'missing'} status", 404, response.status_code)
    check("TC-007 POST /tasks {category_id:'missing'} body", {"detail": "Category not found"}, response.json())
    check("TC-007 no task created after 404", [], client.get("/tasks").json())


# TC-008 (EC-04): a well-formed but unknown UUID is 404 even when other categories exist.
def test_create_task_with_unknown_uuid_category_is_404(client):
    create_category(client, "Work")
    response = client.post("/tasks", json={"title": "A", "category_id": str(uuid4())})
    check("TC-008 POST /tasks with unknown UUID category_id status", 404, response.status_code)
    check("TC-008 POST /tasks with unknown UUID category_id body", {"detail": "Category not found"}, response.json())
    check("TC-008 no task created after 404", [], client.get("/tasks").json())


# TC-009 (EC-05): category_id of non-string type -> 422, no task created.
def test_create_task_with_integer_category_is_422(client):
    response = client.post("/tasks", json={"title": "A", "category_id": 123})
    check("TC-009 POST /tasks {category_id:123} status", 422, response.status_code)
    check("TC-009 422 body is FastAPI validation list", True, isinstance(response.json().get("detail"), list))
    check("TC-009 no task created after 422", [], client.get("/tasks").json())


# TC-010 (EC-05): missing title -> 422 even with a valid category, no task created.
def test_create_task_without_title_is_422(client):
    category = create_category(client, "Work")
    response = client.post("/tasks", json={"category_id": category["id"]})
    check("TC-010 POST /tasks without title status", 422, response.status_code)
    check("TC-010 no task created after 422", [], client.get("/tasks").json())


# TC-011 (EC-06): two tasks with the same category are both listed with that category_id.
def test_two_tasks_share_one_category(client):
    category = create_category(client, "Work")
    first = client.post("/tasks", json={"title": "A", "category_id": category["id"]}).json()
    second = client.post("/tasks", json={"title": "B", "category_id": category["id"]}).json()
    listed = tasks_by_id(client)
    check("TC-011 GET /tasks lists both tasks", {first.get("id"), second.get("id")}, set(listed))
    check(
        "TC-011 both tasks carry the shared category_id",
        [category["id"], category["id"]],
        [listed[first["id"]].get("category_id"), listed[second["id"]].get("category_id")],
    )


# TC-012 (EC-22): renaming the category keeps the task's category_id.
def test_rename_category_keeps_task_category(client):
    category = create_category(client, "Work")
    created = client.post("/tasks", json={"title": "A", "category_id": category["id"]}).json()
    response = client.patch(f"/categories/{category['id']}", json={"name": "New"})
    check("TC-012 PATCH /categories/{id} status", 200, response.status_code)
    check("TC-012 PATCH /categories/{id} body is JSON null", None, response.json())
    check(
        "TC-012 after category rename GET /tasks must still show category_id = C.id",
        [{"id": created.get("id"), "title": "A", "completed": False, "category_id": category["id"]}],
        client.get("/tasks").json(),
    )


# TC-013 (EC-23, POST part): id of a deleted category -> 404 Category not found, no task created.
def test_create_task_with_deleted_category_is_404(client):
    category = create_category(client, "Work")
    client.delete(f"/categories/{category['id']}")
    response = client.post("/tasks", json={"title": "A", "category_id": category["id"]})
    check("TC-013 POST /tasks with deleted category id status", 404, response.status_code)
    check("TC-013 POST /tasks with deleted category id body", {"detail": "Category not found"}, response.json())
    check("TC-013 no task created after 404", [], client.get("/tasks").json())


# TC-014 (task 002 AC: tasks.category_id string nullable, FK categories.id ON DELETE SET NULL).
def test_tasks_category_id_column_schema(client, db_engine):
    inspector = inspect(db_engine)
    columns = {c["name"]: c for c in inspector.get_columns("tasks")}
    check("TC-014 table `tasks` must have column `category_id`", True, "category_id" in columns)
    check("TC-014 `tasks.category_id` must be nullable", True, columns.get("category_id", {}).get("nullable"))
    fks = [
        {
            "constrained_columns": fk["constrained_columns"],
            "referred_table": fk["referred_table"],
            "referred_columns": fk["referred_columns"],
            "ondelete": (fk.get("options") or {}).get("ondelete", "").upper(),
        }
        for fk in inspector.get_foreign_keys("tasks")
    ]
    check(
        "TC-014 `tasks.category_id` must be a FK to categories.id with ON DELETE SET NULL",
        [{"constrained_columns": ["category_id"], "referred_table": "categories", "referred_columns": ["id"], "ondelete": "SET NULL"}],
        fks,
    )


# TC-015 (EC-03, persistence): the category is stored in tasks.category_id in the database.
def test_task_category_is_stored_in_db(client, db_engine):
    category = create_category(client, "Work")
    created = client.post("/tasks", json={"title": "A", "category_id": category["id"]}).json()
    stored = None
    if "category_id" in {c["name"] for c in inspect(db_engine).get_columns("tasks")}:
        with db_engine.connect() as connection:
            stored = connection.execute(
                text("SELECT category_id FROM tasks WHERE id = :id"), {"id": created.get("id")}
            ).scalar()
    check("TC-015 row in table `tasks` must store category_id = C.id", category["id"], stored)
