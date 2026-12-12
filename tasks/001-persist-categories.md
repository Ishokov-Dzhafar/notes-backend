# 001: Категории хранятся в БД

- **Type:** Story
- **Blocked by:** none
- **Spec:** [docs/factory/categorization/spec.md](../docs/factory/categorization/spec.md)

## Behavior

Эндпоинты `/categories` работают с таблицей `categories` в БД вместо process-local списка, контракт `/categories` не меняется.

## Edge cases

EC-07, EC-25.

## Acceptance criteria

- В `app/models/` есть ORM-модель категории на `BaseBD` с таблицей `categories`: `id` (string UUID, PK, генерируется сервером), `name` (string, not null). Модель зарегистрирована до `create_all` при старте.
- Список `categories` в `app/api/routes/categories.py` удалён; в коде нет process-local хранилища категорий.
- `GET /categories` → 200, список `{"id": "<uuid string>", "name": "<string>"}` из БД.
- `POST /categories {"name": "X"}` → 201, JSON `null`; категория видна в `GET /categories`, `GET /tasks` не меняется (EC-07).
- `PATCH /categories/{id} {"name": "New"}` → 200 `null`, имя изменено; `PATCH /categories/missing {"name": "X"}` → 200 `null`, ничего не меняется.
- `DELETE /categories/{id}` → 204, пустое тело, категории нет в `GET /categories`; `DELETE /categories/missing` → 204.
- `POST /categories {}` и `PATCH /categories/missing {}` → 422.
- Тестовая фикстура `client` в `tests/conftest.py` использует изолированную SQLite-БД с включёнными внешними ключами и сбрасывает категории через неё, а не через список в памяти.
- Новые зависимости в `pyproject.toml` не добавлены.
- EC-07 и EC-25 покрыты тестами; `.venv/bin/python -m pytest -q` завершается с кодом 0.
