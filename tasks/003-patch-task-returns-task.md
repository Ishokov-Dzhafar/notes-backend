# 003: PATCH задачи возвращает обновлённую задачу

- **Type:** Story
- **Blocked by:** [002-create-task-with-category](002-create-task-with-category.md)
- **Spec:** [docs/factory/categorization/spec.md](../docs/factory/categorization/spec.md)

## Behavior

`PATCH /tasks/{task_id}` находит задачу по id, обновляет `title`/`completed` и возвращает её (200), а для отсутствующей задачи отвечает 404 `{"detail": "Task not found"}` вместо 500.

## Edge cases

EC-08, EC-09, EC-13, EC-15, EC-24.

## Acceptance criteria

- Поиск задачи по id работает (ошибка вызова `Session.get()` исправлена).
- `PATCH /tasks/{T.id} {"completed": true}` → 200, тело — T с `completed: true` и прежним `category_id` (EC-08).
- `PATCH /tasks/{T.id} {"title": "B"}` → 200, `title: "B"`, остальные поля без изменений (EC-09).
- `PATCH /tasks/{T.id} {}` и `PATCH /tasks/{T.id} {"title": null, "completed": null}` → 200, тело равно T без изменений (EC-13, EC-24).
- `PATCH /tasks/missing {"completed": true}` и `PATCH /tasks/missing {"category_id": "missing"}` → 404 `{"detail": "Task not found"}` (EC-15).
- Ответ `PATCH` содержит ровно ключи `id`, `title`, `completed`, `category_id`.
- Вариант `PATCH` в старом тесте `test_existing_task_lookup_failure_is_preserved` (ожидает 500) заменён тестами на новое поведение.
- Перечисленные EC покрыты тестами; `.venv/bin/python -m pytest -q` завершается с кодом 0.
