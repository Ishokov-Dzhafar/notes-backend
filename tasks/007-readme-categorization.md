# 007: README описывает категоризацию задач

- **Type:** Story
- **Blocked by:** [004-patch-task-category](004-patch-task-category.md), [005-delete-missing-task-404](005-delete-missing-task-404.md), [006-delete-category-unlinks-tasks](006-delete-category-unlinks-tasks.md)
- **Spec:** [docs/factory/categorization/spec.md](../docs/factory/categorization/spec.md)

## Behavior

README соответствует новому поведению API и предупреждает о необходимости пересоздать локальную БД.

## Edge cases

Нет (документация; покрывает AC-06 спецификации).

## Acceptance criteria

- В README есть одна строка о том, что после обновления локальную БД нужно пересоздать, так как `create_all` не добавляет `category_id` в существующую таблицу `tasks`.
- Таблица «API behavior» описывает `category_id` в задачах, `PATCH /tasks/{task_id}` возвращает задачу, 404 `{"detail": "Task not found"}` для отсутствующей задачи в `PATCH`/`DELETE`, 404 `{"detail": "Category not found"}` для несуществующей категории.
- «Known limitations» больше не упоминает process-local категории и ошибку `Session.get()`; категории хранятся в PostgreSQL.
- Код и тесты не меняются; `.venv/bin/python -m pytest -q` завершается с кодом 0.
