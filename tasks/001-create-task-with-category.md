# 001: Create a task with an optional category link

- **Type:** Story
- **Blocked by:** none
- **Spec:** [categories-in-task](../docs/factory/categories-in-task/spec.md)

## Behavior

`POST /tasks` accepts an optional `category_id`, validates it against existing categories, and every task response carries `category_id` (`null` when unlinked).

## Edge cases

EC-01, EC-02, EC-03, EC-04, EC-05, EC-06

## Acceptance criteria

- `TaskORM.category_id` is a nullable string column with no foreign key.
- Task objects returned by `POST /tasks` and `GET /tasks` have exactly the keys `id`, `title`, `completed`, `category_id`.
- `POST /tasks` without `category_id` or with `null` returns 201 and `category_id` is `null`.
- `POST /tasks` with an existing category id returns 201 and the same id appears in `GET /tasks`.
- `POST /tasks` with an unknown id or `""` returns 404 `{"detail": "Category not found"}` and no task is created.
- `POST /tasks` with a non-string `category_id` (e.g. `123`) returns 422.
