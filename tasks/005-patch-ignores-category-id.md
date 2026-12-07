# 005: PATCH /tasks ignores category_id

- **Type:** Story
- **Blocked by:** [001-create-task-with-category](001-create-task-with-category.md)
- **Spec:** [categories-in-task](../docs/factory/categories-in-task/spec.md)

## Behavior

A `category_id` sent in a `PATCH /tasks/{task_id}` body does not change the task's link.

## Edge cases

EC-16

## Acceptance criteria

- For a task linked to category A, a PATCH body containing `category_id` of B (or `null`) leaves `category_id` equal to A in the response and in `GET /tasks`.
- Other PATCH behavior (status codes, fields) is unchanged; the existing PATCH tests still pass.
