"""Task 001: categories persisted in the database (EC-07, EC-25)."""
from uuid import UUID, uuid4

from sqlalchemy import inspect, text

from app.db.base import BaseBD
from conftest import make_sqlite_engine, use_engine
from factory_check import check


def is_uuid_string(value):
    try:
        return isinstance(value, str) and str(UUID(value)) == value
    except ValueError:
        return False


def category_rows(engine):
    """Rows of the `categories` table as sorted [id, name] pairs, or None if no table."""
    if not inspect(engine).has_table("categories"):
        return None
    with engine.connect() as connection:
        rows = connection.execute(text("SELECT id, name FROM categories")).all()
    return sorted([row.id, row.name] for row in rows)


def create_category(client, name):
    client.post("/categories", json={"name": name})
    return next(c for c in client.get("/categories").json() if c["name"] == name)


# TC-001 (EC-25): a fresh database has no categories.
def test_categories_start_empty(client):
    response = client.get("/categories")
    check("TC-001 GET /categories on empty DB status", 200, response.status_code)
    check("TC-001 GET /categories on empty DB body", [], response.json())


# TC-002 (EC-25): POST /categories keeps returning 201 with JSON null.
def test_create_category_returns_201_null(client):
    response = client.post("/categories", json={"name": "Work"})
    check("TC-002 POST /categories status", 201, response.status_code)
    check("TC-002 POST /categories body is JSON null", None, response.json())


# TC-003 (EC-07, EC-25): created category is listed with a server-generated UUID string id.
def test_created_category_is_listed_with_uuid_id(client):
    client.post("/categories", json={"name": "Work"})
    response = client.get("/categories")
    check("TC-003 GET /categories status", 200, response.status_code)
    body = response.json()
    check("TC-003 GET /categories has exactly one category", 1, len(body))
    check("TC-003 category keys", {"id", "name"}, set(body[0]))
    check("TC-003 category name", "Work", body[0]["name"])
    check("TC-003 category id is a UUID string", True, is_uuid_string(body[0]["id"]))


# TC-004 (EC-07): creating a category without tasks does not change GET /tasks.
def test_create_category_does_not_change_tasks(client):
    task = client.post("/tasks", json={"title": "Portfolio"}).json()
    before = client.get("/tasks").json()
    client.post("/categories", json={"name": "Work"})
    check("TC-004 GET /tasks unchanged after POST /categories", before, client.get("/tasks").json())
    check("TC-004 task still listed", [task["id"]], [t["id"] for t in client.get("/tasks").json()])


# TC-005 (EC-25): PATCH an existing category renames it and returns 200 null.
def test_patch_existing_category_renames(client):
    category = create_category(client, "Work")
    response = client.patch(f"/categories/{category['id']}", json={"name": "Home"})
    check("TC-005 PATCH existing category status", 200, response.status_code)
    check("TC-005 PATCH existing category body is JSON null", None, response.json())
    check(
        "TC-005 category renamed, id kept",
        [{"id": category["id"], "name": "Home"}],
        client.get("/categories").json(),
    )


# TC-006 (EC-25): PATCH a missing id returns 200 null and changes nothing.
def test_patch_missing_category_is_noop(client):
    category = create_category(client, "Work")
    response = client.patch("/categories/missing", json={"name": "Home"})
    check("TC-006 PATCH /categories/missing status", 200, response.status_code)
    check("TC-006 PATCH /categories/missing body is JSON null", None, response.json())
    check("TC-006 existing categories unchanged", [category], client.get("/categories").json())


# TC-007 (EC-25): DELETE an existing category returns 204 with empty body and removes it.
def test_delete_existing_category(client):
    category = create_category(client, "Work")
    response = client.delete(f"/categories/{category['id']}")
    check("TC-007 DELETE existing category status", 204, response.status_code)
    check("TC-007 DELETE existing category body is empty", b"", response.content)
    check("TC-007 category no longer listed", [], client.get("/categories").json())


# TC-008 (EC-25): DELETE a missing id returns 204 and changes nothing.
def test_delete_missing_category_is_noop(client):
    category = create_category(client, "Work")
    response = client.delete("/categories/missing")
    check("TC-008 DELETE /categories/missing status", 204, response.status_code)
    check("TC-008 existing categories unchanged", [category], client.get("/categories").json())


# TC-009 (EC-25): POST /categories without name is 422 and creates nothing.
def test_create_category_without_name_is_422(client):
    response = client.post("/categories", json={})
    check("TC-009 POST /categories {} status", 422, response.status_code)
    check("TC-009 nothing created", [], client.get("/categories").json())


# TC-010 (EC-25): PATCH /categories/missing without name is 422.
def test_patch_category_without_name_is_422(client):
    response = client.patch("/categories/missing", json={})
    check("TC-010 PATCH /categories/missing {} status", 422, response.status_code)


# TC-011 (task 001 AC: model with table `categories`, registered before create_all):
# startup creates the `categories` table.
def test_startup_creates_categories_table(client, db_engine):
    check(
        "TC-011 startup must create table `categories` in the database",
        True,
        inspect(db_engine).has_table("categories"),
    )


# TC-012 (task 001 AC: POST stores in DB): POST /categories inserts a row into `categories`.
def test_create_category_is_stored_in_db(client, db_engine):
    client.post("/categories", json={"name": "Work"})
    listed = client.get("/categories").json()
    check(
        "TC-012 POST /categories must insert a row (id, name) into table `categories`",
        sorted([c["id"], c["name"]] for c in listed),
        category_rows(db_engine),
    )
    check("TC-012 one row stored", 1, len(category_rows(db_engine) or []))


# TC-013 (task 001 AC: GET reads from DB): a row in `categories` is returned by GET /categories.
def test_get_categories_reads_from_db(client, db_engine):
    check(
        "TC-013 table `categories` must exist to read categories from DB",
        True,
        inspect(db_engine).has_table("categories"),
    )
    category_id = str(uuid4())
    with db_engine.begin() as connection:
        connection.execute(
            text("INSERT INTO categories (id, name) VALUES (:id, :name)"),
            {"id": category_id, "name": "FromDB"},
        )
    check(
        "TC-013 GET /categories must return rows stored in table `categories`",
        [{"id": category_id, "name": "FromDB"}],
        client.get("/categories").json(),
    )


# TC-014 (task 001 AC: PATCH stores in DB): renaming updates the row in `categories`.
def test_patch_category_is_stored_in_db(client, db_engine):
    category = create_category(client, "Work")
    client.patch(f"/categories/{category['id']}", json={"name": "Home"})
    check(
        "TC-014 PATCH /categories/{id} must update the name in table `categories`",
        [[category["id"], "Home"]],
        category_rows(db_engine),
    )


# TC-015 (task 001 AC: DELETE stores in DB): deleting removes the row from `categories`.
def test_delete_category_is_stored_in_db(client, db_engine):
    category = create_category(client, "Work")
    client.delete(f"/categories/{category['id']}")
    check(
        "TC-015 DELETE /categories/{id} must remove the row from table `categories`",
        [],
        category_rows(db_engine),
    )


# TC-016 (task 001 AC / AC-03: no process-local storage): categories follow the
# database, so switching to a fresh empty database shows no categories.
def test_categories_do_not_survive_a_fresh_database(client):
    client.post("/categories", json={"name": "Work"})
    fresh = make_sqlite_engine()
    try:
        BaseBD.metadata.create_all(fresh)
        use_engine(fresh)
        check(
            "TC-016 GET /categories on a fresh empty DB must be [] (no process-local storage)",
            [],
            client.get("/categories").json(),
        )
    finally:
        BaseBD.metadata.drop_all(fresh)
        fresh.dispose()


# TC-017 (task 001 AC: fixture uses SQLite with foreign keys on; needed by EC-20).
def test_fixture_enforces_foreign_keys(client, db_engine):
    with db_engine.connect() as connection:
        enabled = connection.execute(text("PRAGMA foreign_keys")).scalar()
    check("TC-017 test SQLite DB has foreign keys enabled", 1, enabled)
