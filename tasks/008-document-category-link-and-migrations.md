# 008: Document category link and migrations

- **Type:** Story
- **Blocked by:** [007-alembic-downgrade](007-alembic-downgrade.md), [003-list-category-tasks](003-list-category-tasks.md), [004-delete-category-unlinks-tasks](004-delete-category-unlinks-tasks.md), [002-filter-tasks-by-category](002-filter-tasks-by-category.md)
- **Spec:** [categories-in-task](../docs/factory/categories-in-task/spec.md)

## Behavior

README and AGENTS.md describe the category link, the new endpoints, and the migration workflow.

## Edge cases

none (documentation only; covers spec acceptance criterion 8)

## Acceptance criteria

- README documents `category_id` on `POST /tasks`, the `category_id` query parameter on `GET /tasks`, `GET /categories/{id}/tasks`, and the unlink on `DELETE /categories/{id}`.
- README documents how to run `alembic upgrade head`, to run it before the first start on a fresh database, and `alembic stamp` for a database whose `tasks` table was created by startup `create_all`.
- README known limitations state: migrations exist, categories are still not persisted, links can dangle after a restart.
- The statement "schema migrations are not configured" in `AGENTS.md` is updated.
- `make test` passes (SQLite and PostgreSQL).
