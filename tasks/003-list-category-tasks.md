# 003: List tasks of a category

- **Type:** Story
- **Blocked by:** [001-create-task-with-category](001-create-task-with-category.md)
- **Spec:** [categories-in-task](../docs/factory/categories-in-task/spec.md)

## Behavior

`GET /categories/{id}/tasks` returns the tasks linked to an existing category.

## Edge cases

EC-13, EC-14, EC-15, EC-20

## Acceptance criteria

- Existing category with linked tasks: 200 with exactly those tasks, each with keys `id`, `title`, `completed`, `category_id`.
- Existing category with no tasks: 200 `[]`.
- Unknown id: 404 `{"detail": "Category not found"}`.
- A task whose category no longer exists in memory is still returned by `GET /tasks` with its old `category_id`, while `GET /categories/{id}/tasks` for that id returns 404.
