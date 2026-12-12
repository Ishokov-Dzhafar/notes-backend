# 004: PATCH задачи меняет её категорию

- **Type:** Story
- **Blocked by:** [003-patch-task-returns-task](003-patch-task-returns-task.md)
- **Spec:** [docs/factory/categorization/spec.md](../docs/factory/categorization/spec.md)

## Behavior

`PATCH /tasks/{task_id}` принимает `category_id`: id существующей категории назначает или заменяет категорию, `null` снимает её, отсутствие поля оставляет как есть, несуществующая категория даёт 404 без изменений задачи.

## Edge cases

EC-10, EC-11, EC-12, EC-14, EC-16, EC-23 (часть `PATCH /tasks`).

## Acceptance criteria

- Задача без категории; `PATCH {"category_id": C.id}` → 200, `category_id: C.id`; `GET /tasks` отражает изменение (EC-10).
- Задача с C1; `PATCH {"category_id": C2.id}` → 200, `category_id: C2.id`; C1 и C2 остаются в `GET /categories` (EC-11).
- Задача с C; `PATCH {"category_id": null}` → 200, `category_id: null`; C остаётся в `GET /categories` (EC-12).
- `PATCH /tasks/{T.id} {"title": "B", "category_id": "missing"}` → 404 `{"detail": "Category not found"}`; в `GET /tasks` у T не изменены ни `title`, ни `category_id` (EC-14).
- `PATCH /tasks/{T.id} {"category_id": C.id}`, где C удалена, → 404 `{"detail": "Category not found"}`, T без изменений (EC-23).
- `PATCH /tasks/{T.id} {"category_id": 123}` → 422, T без изменений (EC-16).
- Порядок проверок: валидация тела (422), затем существование задачи (404 `Task not found`), затем существование категории (404 `Category not found`).
- Перечисленные EC покрыты тестами; `.venv/bin/python -m pytest -q` завершается с кодом 0.
