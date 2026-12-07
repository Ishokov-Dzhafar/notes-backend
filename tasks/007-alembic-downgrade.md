# 007: Alembic downgrade removes category_id

- **Type:** Story
- **Blocked by:** [006-alembic-upgrade](006-alembic-upgrade.md)
- **Spec:** [categories-in-task](../docs/factory/categories-in-task/spec.md)

## Behavior

`alembic downgrade -1` from head drops the `category_id` column and keeps the table and its rows.

## Edge cases

EC-19

## Acceptance criteria

- Automated test: after `upgrade head` on a database with task rows, `alembic downgrade -1` removes `tasks.category_id`; `tasks` and its rows remain.
- The test passes on SQLite and PostgreSQL.
