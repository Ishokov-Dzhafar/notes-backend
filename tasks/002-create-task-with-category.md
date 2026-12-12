# 002: Задача создаётся с необязательной категорией

- **Type:** Story
- **Blocked by:** [001-persist-categories](001-persist-categories.md)
- **Spec:** [docs/factory/categorization/spec.md](../docs/factory/categorization/spec.md)

## Behavior

`POST /tasks` принимает необязательный `category_id`, а `GET /tasks` и `POST /tasks` возвращают задачу с ключом `category_id` (строка или `null`).

## Edge cases

EC-01, EC-02, EC-03, EC-04, EC-05, EC-06, EC-22, EC-23 (часть `POST /tasks`).

## Acceptance criteria

- В таблице `tasks` есть колонка `category_id` (string, nullable), FK на `categories.id` с `ON DELETE SET NULL`.
- `POST /tasks {"title": "A"}` и `POST /tasks {"title": "A", "category_id": null}` → 201, `{"id": <uuid>, "title": "A", "completed": false, "category_id": null}` (EC-01, EC-02).
- `POST /tasks` с `category_id` существующей категории → 201, `category_id` равен id категории; `GET /tasks` содержит задачу с этим `category_id` (EC-03). Две задачи с одной категорией обе видны с этим `category_id` (EC-06).
- `POST /tasks` с `category_id`, которого нет среди категорий (в том числе id удалённой категории), → 404 `{"detail": "Category not found"}`, задача не создаётся (EC-04, EC-23).
- `POST /tasks {"title": "A", "category_id": 123}` или без `title` → 422, задача не создаётся (EC-05).
- `PATCH /categories/{C.id} {"name": "New"}` → 200 `null`, у задачи с категорией C `category_id` по-прежнему `C.id` в `GET /tasks` (EC-22).
- Ответы `GET /tasks` и `POST /tasks` содержат ровно ключи `id`, `title`, `completed`, `category_id`.
- Перечисленные EC покрыты тестами на SQLite с включёнными внешними ключами; `.venv/bin/python -m pytest -q` завершается с кодом 0.
