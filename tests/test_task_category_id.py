from sqlalchemy import String

from app.models.task import TaskORM


# TC-001 (EC-01): POST with only title returns 201 and category_id null.
def test_create_task_without_category_id_returns_null(client, check):
    response = client.post("/tasks", json={"title": "Portfolio"})
    check("TC-001 EC-01 POST status", 201, response.status_code)
    body = response.json()
    check("TC-001 EC-01 POST body has category_id key", True, "category_id" in body)
    check("TC-001 EC-01 POST category_id is null", None, body.get("category_id"))


# TC-002 (EC-01, AC1): POST response has exactly the TaskSchema keys.
def test_create_task_response_shape(client, check):
    body = client.post("/tasks", json={"title": "Portfolio"}).json()
    check(
        "TC-002 POST response keys",
        {"id", "title", "completed", "category_id"},
        set(body),
    )


# TC-003 (EC-01): GET /tasks returns category_id null for every item.
def test_list_tasks_every_item_has_null_category_id(client, check):
    client.post("/tasks", json={"title": "One"})
    client.post("/tasks", json={"title": "Two"})
    items = client.get("/tasks").json()
    check("TC-003 item count", 2, len(items))
    check(
        "TC-003 every item has category_id key",
        [True, True],
        ["category_id" in item for item in items],
    )
    check(
        "TC-003 every category_id is null",
        [None, None],
        [item.get("category_id") for item in items],
    )


# TC-004 (EC-01): GET item equals the POST response.
def test_list_item_matches_created_task(client, check):
    created = client.post("/tasks", json={"title": "Portfolio"}).json()
    check("TC-004 GET equals POST body", [created], client.get("/tasks").json())
    check("TC-004 created category_id", None, created.get("category_id", "missing"))


def _make_category(client, name="Work"):
    client.post("/categories", json={"name": name})
    return client.get("/categories").json()[-1]["id"]


# TC-006 (EC-02): POST with an existing category id returns 201 with that id.
def test_create_task_with_existing_category(client, check):
    category_id = _make_category(client)
    response = client.post("/tasks", json={"title": "Linked", "category_id": category_id})
    check("TC-006 EC-02 POST status", 201, response.status_code)
    body = response.json()
    check("TC-006 EC-02 POST category_id", category_id, body.get("category_id"))
    check(
        "TC-006 EC-02 POST keys",
        {"id", "title", "completed", "category_id"},
        set(body),
    )


# TC-007 (EC-02): GET /tasks shows the linked category id.
def test_list_shows_linked_category_id(client, check):
    category_id = _make_category(client)
    created = client.post("/tasks", json={"title": "Linked", "category_id": category_id}).json()
    check("TC-007 EC-02 GET equals POST body", [created], client.get("/tasks").json())
    check(
        "TC-007 EC-02 GET category_id",
        [category_id],
        [item.get("category_id") for item in client.get("/tasks").json()],
    )


# TC-008 (EC-03): unknown category id gives 404 with exact body.
def test_create_task_unknown_category_returns_404(client, check):
    response = client.post("/tasks", json={"title": "Orphan", "category_id": "missing"})
    check("TC-008 EC-03 status", 404, response.status_code)
    check("TC-008 EC-03 body", {"detail": "Category not found"}, response.json())


# TC-009 (EC-03): no task is created after a 404.
def test_create_task_unknown_category_creates_nothing(client, check):
    client.post("/tasks", json={"title": "Orphan", "category_id": "missing"})
    check("TC-009 EC-03 GET /tasks empty", [], client.get("/tasks").json())


# TC-010 (EC-03): a valid category does not make an unknown one valid.
def test_create_task_unknown_category_with_other_category_existing(client, check):
    _make_category(client)
    response = client.post("/tasks", json={"title": "Orphan", "category_id": "missing"})
    check("TC-010 EC-03 status", 404, response.status_code)
    check("TC-010 EC-03 GET /tasks empty", [], client.get("/tasks").json())


# TC-011 (EC-04): explicit null category_id gives 201 and null.
def test_create_task_with_null_category_id(client, check):
    response = client.post("/tasks", json={"title": "Null", "category_id": None})
    check("TC-011 EC-04 status", 201, response.status_code)
    body = response.json()
    check("TC-011 EC-04 category_id key present", True, "category_id" in body)
    check("TC-011 EC-04 category_id", None, body.get("category_id"))
    check("TC-011 EC-04 GET category_ids", [None], [t.get("category_id") for t in client.get("/tasks").json()])


# TC-012 (EC-05): non-string category_id gives 422 and creates nothing.
def test_create_task_numeric_category_id_returns_422(client, check):
    response = client.post("/tasks", json={"title": "Num", "category_id": 123})
    check("TC-012 EC-05 status", 422, response.status_code)
    check("TC-012 EC-05 no task created", [], client.get("/tasks").json())


# TC-013 (EC-05): other non-string types give 422 too.
def test_create_task_non_string_category_id_types_return_422(client, check):
    statuses = [
        client.post("/tasks", json={"title": "T", "category_id": value}).status_code
        for value in (True, ["a"], {"a": 1})
    ]
    check("TC-013 EC-05 statuses for bool/list/object", [422, 422, 422], statuses)


# TC-014 (EC-06): empty string category_id gives 404, even with categories existing.
def test_create_task_empty_category_id_returns_404(client, check):
    _make_category(client)
    response = client.post("/tasks", json={"title": "Empty", "category_id": ""})
    check("TC-014 EC-06 status", 404, response.status_code)
    check("TC-014 EC-06 body", {"detail": "Category not found"}, response.json())
    check("TC-014 EC-06 no task created", [], client.get("/tasks").json())


# TC-015 (contract 422): missing title still gives 422 when category_id is given.
def test_create_task_missing_title_returns_422(client, check):
    category_id = _make_category(client)
    response = client.post("/tasks", json={"category_id": category_id})
    check("TC-015 missing title status", 422, response.status_code)


# TC-016 (EC-02): two tasks may link to the same category.
def test_two_tasks_same_category(client, check):
    category_id = _make_category(client)
    client.post("/tasks", json={"title": "A", "category_id": category_id})
    client.post("/tasks", json={"title": "B", "category_id": category_id})
    check(
        "TC-016 EC-02 both linked",
        [category_id, category_id],
        [t["category_id"] for t in client.get("/tasks").json()],
    )


# TC-017 (EC-01, EC-02): created task keeps its title, is not completed, and has an id.
def test_created_task_title_completed_and_id(client, check):
    category_id = _make_category(client)
    for case, payload in (
        ("without category", {"title": "Plain"}),
        ("with category", {"title": "Linked", "category_id": category_id}),
    ):
        body = client.post("/tasks", json=payload).json()
        check(f"TC-017 {case} title", payload["title"], body.get("title"))
        check(f"TC-017 {case} completed", False, body.get("completed"))
        check(f"TC-017 {case} id is non-empty string", True, isinstance(body.get("id"), str) and body["id"] != "")
    listed = client.get("/tasks").json()
    check("TC-017 GET titles", ["Plain", "Linked"], [t["title"] for t in listed])
    check("TC-017 GET completed", [False, False], [t["completed"] for t in listed])


# TC-018 (EC-02): any existing category is accepted, not only the first or the last.
def test_create_task_with_each_of_several_categories(client, check):
    ids = [_make_category(client, name) for name in ("A", "B", "C")]
    statuses = []
    linked = []
    for category_id in ids:
        response = client.post("/tasks", json={"title": "T", "category_id": category_id})
        statuses.append(response.status_code)
        linked.append(response.json().get("category_id"))
    check("TC-018 EC-02 statuses", [201, 201, 201], statuses)
    check("TC-018 EC-02 linked ids", ids, linked)
    check("TC-018 EC-02 GET ids", ids, [t["category_id"] for t in client.get("/tasks").json()])


# TC-019 (EC-03): 404 for unknown id when there are no categories at all, body exact.
def test_create_task_unknown_category_without_any_category(client, check):
    response = client.post("/tasks", json={"title": "Orphan", "category_id": "x"})
    check("TC-019 EC-03 status", 404, response.status_code)
    check("TC-019 EC-03 body", {"detail": "Category not found"}, response.json())


# TC-020 (EC-06): "" is rejected with 404 also when no category exists.
def test_create_task_empty_category_id_without_any_category(client, check):
    response = client.post("/tasks", json={"title": "Empty", "category_id": ""})
    check("TC-020 EC-06 status", 404, response.status_code)
    check("TC-020 EC-06 body", {"detail": "Category not found"}, response.json())


# TC-021 (EC-03): matching is exact, a prefix or different case of a real id is unknown.
def test_create_task_category_id_must_match_exactly(client, check):
    category_id = _make_category(client)
    statuses = [
        client.post("/tasks", json={"title": "T", "category_id": value}).status_code
        for value in (category_id[:-1], category_id.upper() + "x", category_id + " ")
    ]
    check("TC-021 EC-03 statuses for near-miss ids", [404, 404, 404], statuses)
    check("TC-021 EC-03 no task created", [], client.get("/tasks").json())


# TC-022 (contract GET filter): ?category_id= returns only tasks linked to that id, exact keys.
def test_list_filter_by_category_id(client, check):
    a = _make_category(client, "A")
    b = _make_category(client, "B")
    client.post("/tasks", json={"title": "ta", "category_id": a})
    client.post("/tasks", json={"title": "tb", "category_id": b})
    client.post("/tasks", json={"title": "tn"})
    items = client.get("/tasks", params={"category_id": a}).json()
    check("TC-022 filter titles", ["ta"], [t["title"] for t in items])
    check("TC-022 filter keys", [{"id", "title", "completed", "category_id"}], [set(t) for t in items])
    check("TC-022 unknown id gives []", [], client.get("/tasks", params={"category_id": "nope"}).json())
    check("TC-022 no param gives all", ["ta", "tb", "tn"], [t["title"] for t in client.get("/tasks").json()])


# TC-005 (AC: ORM column): nullable string column named category_id, no foreign key.
def test_task_orm_category_id_column(check):
    columns = TaskORM.__table__.columns
    check("TC-005 column exists", True, "category_id" in columns)
    column = columns["category_id"] if "category_id" in columns else None
    check("TC-005 column nullable", True, column is not None and column.nullable)
    check(
        "TC-005 column is string type",
        True,
        column is not None and isinstance(column.type, String),
    )
    check(
        "TC-005 column has no foreign key",
        True,
        column is not None and len(column.foreign_keys) == 0,
    )
