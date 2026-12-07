# Spec: optional category link on tasks

## Goal

A task can optionally point to a category through a string `category_id`. The link is set at creation, is visible in every task response, and can be used to list the tasks of a category. Schema changes are delivered through Alembic migrations.

## Assumptions

- Work happens on a new branch `feature/task-category-link`. The uncommitted changes in `tests/conftest.py`, `tests/test_postgres.py`, `tests/test_tasks.py` and `tests/test_task_category_id.py` move onto it (git operation done by the developer, not a task with behavior).
- Categories stay in process memory. The database does not enforce the link (no foreign key). Dangling links are possible after a restart.
- Alembic is the migration tool (standard for SQLAlchemy). It is added to `project.dependencies` in `pyproject.toml`.
- Startup `create_all` stays as it is (existing tests rely on it). Migrations are run explicitly with `alembic upgrade head`.

## Out of scope

- Changing a task's link after creation. `PATCH /tasks/{task_id}` is not changed and the known `Session.get()` bug is not fixed. A `category_id` sent in a PATCH body is ignored.
- Fixing the task DELETE bug or any other known limitation.
- Persisting categories, or a foreign key to categories.
- Pagination, sorting, or filters other than `category_id`.
- Removing startup `create_all`.
- Changing category response formats (POST still returns `null`, PATCH still returns `null`).

## Contract

### Task object (all task responses)

```json
{"id": "string", "title": "string", "completed": false, "category_id": "string | null"}
```

`category_id` is always present; it is `null` when the task has no link.

### POST /tasks

- Request: `{"title": "string", "category_id": "string | null"}`. `category_id` is optional; omitted and `null` are equivalent.
- 201: the created task object.
- 404: `category_id` is a string and no category with that id exists. Body: `{"detail": "Category not found"}`. No task is created.
- 422: `category_id` is not a string or null (for example a number), or `title` is missing or invalid (FastAPI default error format).

### GET /tasks

- Optional query parameter `category_id` (string).
- Without the parameter: 200, all tasks (unchanged behavior, now with `category_id`).
- With the parameter: 200, only tasks whose `category_id` equals the value exactly. No existence check on the category. No matches give `[]`.

### GET /categories/{id}/tasks

- 200: list of task objects whose `category_id` equals `{id}`. Empty list if none.
- 404: no category with that id. Body: `{"detail": "Category not found"}`.

### DELETE /categories/{id}

- Unchanged: 204 with empty body, also when the id does not exist.
- New: when the category exists, every task with `category_id == id` gets `category_id = null` in the database, in the same request, before the response. Other tasks are untouched.

### Database

- `tasks.category_id`: nullable string column, no foreign key (`TaskORM.category_id`).
- Alembic is configured in the repository (`alembic.ini`, `migrations/`), reading the URL from `DATABASE_URL` with the same default as the application.
- Revision 1 (baseline): creates the `tasks` table as it exists before this feature.
- Revision 2: adds the nullable `category_id` column to `tasks`. Its downgrade drops the column.
- `alembic upgrade head` on an empty database creates `tasks` with `category_id`. On a database that already has the baseline table it adds the column.
- README documents: how to run migrations, run them before the first start on a fresh database, and `alembic stamp` for a database whose `tasks` table was created by startup `create_all`. README known limitations are updated: migrations exist, categories are still not persisted, links can dangle after a restart.

## Edge cases

- EC-01: `POST /tasks` with only `title` → 201, `category_id` is `null`; the same value appears in `GET /tasks`.
- EC-02: `POST /tasks` with `category_id` of an existing category → 201, response and `GET /tasks` show that id.
- EC-03: `POST /tasks` with `category_id` that matches no category → 404 `{"detail": "Category not found"}`; `GET /tasks` shows no new task.
- EC-04: `POST /tasks` with `"category_id": null` → 201, `category_id` is `null`.
- EC-05: `POST /tasks` with `"category_id": 123` (non-string) → 422.
- EC-06: `POST /tasks` with `"category_id": ""` (no category has an empty id) → 404 `{"detail": "Category not found"}`.
- EC-07: `DELETE /categories/{id}` of an existing category used by two tasks → 204; both tasks have `category_id` null in `GET /tasks`.
- EC-08: `DELETE /categories/{id}` of category A does not change tasks linked to category B or tasks with no link.
- EC-09: `DELETE /categories/{id}` of an unknown id → 204, no task changes.
- EC-10: `GET /tasks?category_id=X` with tasks linked to X, to Y and to none → only the tasks linked to X.
- EC-11: `GET /tasks?category_id=X` where X matches no task or no category → 200 `[]`.
- EC-12: `GET /tasks` without the parameter → all tasks, linked and unlinked.
- EC-13: `GET /categories/{id}/tasks` for an existing category with linked tasks → 200 with exactly those tasks.
- EC-14: `GET /categories/{id}/tasks` for an existing category with no tasks → 200 `[]`.
- EC-15: `GET /categories/{id}/tasks` for an unknown id → 404 `{"detail": "Category not found"}`.
- EC-16: `PATCH /tasks/{task_id}` body containing `category_id` → the field is ignored, the link is not changed (PATCH behavior otherwise unchanged).
- EC-17: `alembic upgrade head` on an empty database → `tasks` exists with the nullable `category_id` column.
- EC-18: `alembic upgrade head` on a database at revision 1 holding existing task rows → the rows are kept and their `category_id` is null.
- EC-19: `alembic downgrade -1` from head → the `category_id` column is removed, the `tasks` table and its rows stay.
- EC-20: A task linked to a category that vanished (restart) is still returned by `GET /tasks` with its old `category_id`; `GET /categories/{id}/tasks` for that id returns 404.

## Acceptance criteria

1. Every task response (POST, GET /tasks, GET /categories/{id}/tasks) has exactly the keys `id`, `title`, `completed`, `category_id`.
2. All status codes and error bodies in the Contract match exactly, including `{"detail": "Category not found"}`.
3. `TaskORM.category_id` is a nullable string column with no foreign key.
4. After deleting a category, no task in the database has `category_id` equal to that id.
5. `alembic upgrade head` and `alembic downgrade -1` work on an empty SQLite or PostgreSQL database and on one at revision 1 (EC-17 to EC-19), verified by automated tests.
6. `alembic` is declared in `project.dependencies` in `pyproject.toml`.
7. The full test suite passes with `make test` (SQLite and PostgreSQL), including all tests added for EC-01 to EC-20.
8. README documents the new endpoints, the query parameter, the migration commands, the `stamp` case, and the updated limitations; `AGENTS.md` statement "schema migrations are not configured" is updated.
