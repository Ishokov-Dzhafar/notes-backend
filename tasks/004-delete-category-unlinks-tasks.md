# 004: Deleting a category unlinks its tasks

- **Type:** Story
- **Blocked by:** [001-create-task-with-category](001-create-task-with-category.md)
- **Spec:** [categories-in-task](../docs/factory/categories-in-task/spec.md)

## Behavior

`DELETE /categories/{id}` of an existing category sets `category_id` to null in the database for every task linked to it, in the same request.

## Edge cases

EC-07, EC-08, EC-09

## Acceptance criteria

- Deleting an existing category used by two tasks returns 204 with empty body; both tasks show `category_id` null in `GET /tasks`.
- After the delete, no task in the database has `category_id` equal to the deleted id.
- Tasks linked to another category and tasks with no link are unchanged.
- Deleting an unknown id returns 204 with empty body and changes no task.
