# 002: Filter GET /tasks by category_id

- **Type:** Story
- **Blocked by:** [001-create-task-with-category](001-create-task-with-category.md)
- **Spec:** [categories-in-task](../docs/factory/categories-in-task/spec.md)

## Behavior

`GET /tasks?category_id=X` returns only the tasks linked to X; without the parameter all tasks are returned.

## Edge cases

EC-10, EC-11, EC-12

## Acceptance criteria

- With tasks linked to X, to Y and to none, `?category_id=X` returns only those linked to X.
- A value matching no task or no category returns 200 `[]` (no existence check).
- Without the parameter, all tasks (linked and unlinked) are returned with status 200.
