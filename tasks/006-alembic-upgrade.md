# 006: Alembic setup with baseline and category_id revisions (upgrade)

- **Type:** Story
- **Blocked by:** [001-create-task-with-category](001-create-task-with-category.md)
- **Spec:** [categories-in-task](../docs/factory/categories-in-task/spec.md)

## Behavior

`alembic upgrade head` creates or updates the `tasks` table so it has the nullable `category_id` column.

## Edge cases

EC-17, EC-18

## Acceptance criteria

- `alembic` is declared in `project.dependencies` in `pyproject.toml`.
- `alembic.ini` and `migrations/` exist; the database URL is read from `DATABASE_URL` with the same default as the application.
- Revision 1 creates `tasks` as it was before this feature (no `category_id`); revision 2 adds the nullable `category_id` column.
- Automated test: `alembic upgrade head` on an empty database creates `tasks` with nullable `category_id`.
- Automated test: on a database at revision 1 with existing task rows, `alembic upgrade head` keeps the rows and their `category_id` is null.
- Both tests pass on SQLite and PostgreSQL.
