# 005: DELETE отсутствующей задачи возвращает 404

- **Type:** Story
- **Blocked by:** [003-patch-task-returns-task](003-patch-task-returns-task.md)
- **Spec:** [docs/factory/categorization/spec.md](../docs/factory/categorization/spec.md)

## Behavior

`DELETE /tasks/{task_id}` удаляет существующую задачу, не трогая её категорию (204), а для отсутствующей задачи отвечает 404 `{"detail": "Task not found"}` вместо 500.

## Edge cases

EC-17, EC-18, EC-19.

## Acceptance criteria

- Задача T с категорией C; `DELETE /tasks/{T.id}` → 204, пустое тело; T нет в `GET /tasks`; C есть в `GET /categories` (EC-17).
- `DELETE /tasks/missing` → 404 `{"detail": "Task not found"}` (EC-18).
- Повторный `DELETE /tasks/{T.id}` → первый 204, второй 404 `{"detail": "Task not found"}` (EC-19).
- Старый тест `test_existing_task_lookup_failure_is_preserved` (ожидает 500) полностью удалён и заменён тестами на новое поведение.
- Перечисленные EC покрыты тестами; `.venv/bin/python -m pytest -q` завершается с кодом 0.
