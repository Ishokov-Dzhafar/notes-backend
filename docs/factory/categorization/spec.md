# Spec: категоризация задач (Task ↔ Category)

## Goal

Связать задачи с категориями: у задачи не больше одной категории (или нет совсем), у категории сколько угодно задач (или ни одной). Удаление задачи не трогает категорию. Удаление категории не удаляет задачи, а снимает у них категорию.

## Out of scope

- Фильтры и эндпоинты задач по категории (`GET /tasks?category_id=...`, `GET /categories/{id}/tasks`).
- Вложенный объект категории в ответе задачи. Возвращается только `category_id`.
- Миграции и Alembic. Схема существующей БД не обновляется автоматически.
- Изменения контракта `/categories`: `POST` по-прежнему возвращает `null`, `PATCH`/`DELETE` для несуществующего id по-прежнему отвечают успехом.
- Ограничения на имя категории (уникальность, пустая строка, длина).
- Обязательные PostgreSQL-проверки и новые PostgreSQL-интеграционные тесты. Проверка на PostgreSQL остаётся ручной, как описано в README.
- Любые другие изменения поведения задач, кроме описанных ниже (например, валидация `title`).

## Data model

- Новая таблица `categories` (ORM-модель на `BaseBD`): `id` (string, UUID, PK, генерируется сервером), `name` (string, not null).
- Таблица `tasks`: новая колонка `category_id` (string, nullable), внешний ключ `categories.id` с `ON DELETE SET NULL`.
- Категории хранятся в БД вместо process-local списка `categories` в `app/api/routes/categories.py`. Список удаляется.
- Правило `ON DELETE SET NULL` должно соблюдаться наблюдаемо через API в тестовом SQLite-фикстуре с включёнными внешними ключами (см. EC-20). Как это обеспечить, решает разработчик.
- Обе модели зарегистрированы до вызова `create_all` при старте.

## Contract

Все тела запросов и ответов в JSON. Ошибки FastAPI-валидации (422) остаются в стандартном формате FastAPI `{"detail": [...]}`. Прикладные ошибки имеют формат `{"detail": "<message>"}`.

### Task representation (`TaskSchema`)

```json
{"id": "<uuid string>", "title": "<string>", "completed": false, "category_id": "<uuid string> | null"}
```

Ключ `category_id` присутствует всегда: строка или `null`.

### `GET /tasks`

- 200, список `TaskSchema` всех задач. Если задач нет, `[]`.

### `POST /tasks`

Тело:

```json
{"title": "<string, required>", "category_id": "<string> | null, optional"}
```

- Поле `category_id` не передано или `null`: 201, задача без категории (`"category_id": null`), `completed: false`.
- `category_id` — id существующей категории: 201, задача с этой категорией.
- `category_id` — строка, которой нет среди категорий: 404 `{"detail": "Category not found"}`. Задача не создаётся.
- `title` отсутствует или `category_id` не строка и не `null` (например, `123`): 422.

### `PATCH /tasks/{task_id}`

Тело (все поля необязательны):

```json
{"title": "<string> | null", "completed": "<bool> | null", "category_id": "<string> | null"}
```

Порядок проверок: (1) валидация тела, 422; (2) задача существует, иначе 404 `{"detail": "Task not found"}`; (3) если передан непустой (не `null`) `category_id`, категория существует, иначе 404 `{"detail": "Category not found"}`.

- `title`/`completed`: не переданы или `null` — поле не меняется (как сейчас).
- `category_id`: не передан — категория не меняется; `null` — категория снимается; id существующей категории — категория назначается или заменяется.
- Успех: 200, тело — обновлённая задача (`TaskSchema`).
- Любая ошибка (404 или 422): задача не меняется ни по одному полю.

### `DELETE /tasks/{task_id}`

- Задача существует: 204, пустое тело. Задача удалена, её категория (если была) остаётся.
- Задачи нет: 404 `{"detail": "Task not found"}`.

### `/categories` (контракт без изменений, теперь хранение в БД)

| Endpoint | Тело запроса | Ответ |
| --- | --- | --- |
| `GET /categories` | — | 200, список `{"id": "<uuid string>", "name": "<string>"}` |
| `POST /categories` | `{"name": "<string, required>"}` | 201, JSON `null` |
| `PATCH /categories/{id}` | `{"name": "<string, required>"}` | 200, JSON `null`. Несуществующий id: тоже 200 `null`, ничего не меняется |
| `DELETE /categories/{id}` | — | 204, пустое тело. Несуществующий id: тоже 204 |

- Без `name`: 422 (для `POST` и `PATCH`).
- `DELETE /categories/{id}` существующей категории: категория удаляется, у всех её задач `category_id` становится `null`, задачи остаются.
- Порядок элементов в `GET /categories` и `GET /tasks` не входит в контракт.

## Edge cases

- **EC-01**: `POST /tasks {"title": "A"}` → 201, `{"id": <uuid>, "title": "A", "completed": false, "category_id": null}`.
- **EC-02**: `POST /tasks {"title": "A", "category_id": null}` → 201, `category_id: null`.
- **EC-03**: категория C существует; `POST /tasks {"title": "A", "category_id": C.id}` → 201, `category_id: C.id`; `GET /tasks` содержит эту задачу с `category_id: C.id`.
- **EC-04**: `POST /tasks {"title": "A", "category_id": "missing"}` → 404 `{"detail": "Category not found"}`; `GET /tasks` → `[]`.
- **EC-05**: `POST /tasks {"title": "A", "category_id": 123}` → 422; задача не создана.
- **EC-06**: две задачи созданы с одним `C.id` → обе в `GET /tasks` с `category_id: C.id`.
- **EC-07**: категория без задач: создана через `POST /categories`, видна в `GET /categories`; `GET /tasks` не меняется.
- **EC-08**: задача T (категория C); `PATCH /tasks/{T.id} {"completed": true}` → 200, тело — T с `completed: true`, `category_id: C.id`.
- **EC-09**: `PATCH /tasks/{T.id} {"title": "B"}` → 200, `title: "B"`, остальные поля без изменений.
- **EC-10**: задача без категории; `PATCH {"category_id": C.id}` → 200, `category_id: C.id`; `GET /tasks` отражает изменение.
- **EC-11**: задача с категорией C1; `PATCH {"category_id": C2.id}` → 200, `category_id: C2.id`; обе категории остаются в `GET /categories`.
- **EC-12**: задача с категорией C; `PATCH {"category_id": null}` → 200, `category_id: null`; C остаётся в `GET /categories`.
- **EC-13**: `PATCH /tasks/{T.id} {}` → 200, тело равно T без изменений.
- **EC-14**: `PATCH /tasks/{T.id} {"title": "B", "category_id": "missing"}` → 404 `{"detail": "Category not found"}`; в `GET /tasks` T без изменений (и `title`, и `category_id`).
- **EC-15**: `PATCH /tasks/missing {"completed": true}` → 404 `{"detail": "Task not found"}`. `PATCH /tasks/missing {"category_id": "missing"}` → тоже 404 `{"detail": "Task not found"}`.
- **EC-16**: `PATCH /tasks/{T.id} {"category_id": 123}` → 422; T без изменений.
- **EC-17**: задача T с категорией C; `DELETE /tasks/{T.id}` → 204, пустое тело; T нет в `GET /tasks`; C есть в `GET /categories`.
- **EC-18**: `DELETE /tasks/missing` → 404 `{"detail": "Task not found"}`.
- **EC-19**: `DELETE /tasks/{T.id}` дважды → первый 204, второй 404 `{"detail": "Task not found"}`.
- **EC-20**: задачи T1, T2 с категорией C; `DELETE /categories/{C.id}` → 204; C нет в `GET /categories`; T1 и T2 есть в `GET /tasks` с `category_id: null`, прочие поля без изменений. Проверяется в SQLite-фикстуре с включёнными внешними ключами.
- **EC-21**: T1 в категории C1, T2 в категории C2; `DELETE /categories/{C1.id}` → у T1 `category_id: null`, у T2 по-прежнему `C2.id`.
- **EC-22**: задача T с категорией C; `PATCH /categories/{C.id} {"name": "New"}` → 200 `null`; у T `category_id` по-прежнему `C.id`.
- **EC-23**: категория C удалена; `POST /tasks {"title": "A", "category_id": C.id}` → 404 `{"detail": "Category not found"}`; `PATCH /tasks/{T.id} {"category_id": C.id}` → 404 `{"detail": "Category not found"}`.
- **EC-24**: `PATCH /tasks/{T.id} {"title": null, "completed": null}` → 200, T без изменений.
- **EC-25**: контракт `/categories` сохранён: `POST` → 201 `null`; `PATCH /categories/missing {"name": "X"}` → 200 `null`; `DELETE /categories/missing` → 204; `POST {}` и `PATCH /categories/missing {}` → 422; id категории — строка UUID.

## Acceptance criteria

- AC-01: Каждый EC-01…EC-25 покрыт автоматическим тестом на SQLite с включёнными внешними ключами, и `.venv/bin/python -m pytest -q` проходит с кодом выхода 0.
- AC-02: В `app/models/` есть ORM-модель категории с таблицей `categories`; `tasks.category_id` — nullable FK на `categories.id` с `ON DELETE SET NULL`. Это проверяет SQLite-тест с включёнными внешними ключами через поведение EC-20.
- AC-03: В коде нет process-local хранилища категорий; тесты сбрасывают состояние категорий через изолированную БД, а не через список в памяти.
- AC-04: Старый тест `test_existing_task_lookup_failure_is_preserved` (ожидает 500) заменён тестами на новое поведение `PATCH`/`DELETE` (EC-08…EC-19).
- AC-05: Ответы `GET /tasks`, `POST /tasks` и `PATCH /tasks/{task_id}` содержат ровно ключи `id`, `title`, `completed`, `category_id`.
- AC-06: README обновлён: (а) одна строка о том, что после обновления локальную БД нужно пересоздать, так как `create_all` не добавляет `category_id` в существующую таблицу `tasks`; (б) таблица «API behavior» и «Known limitations» соответствуют новому поведению (категории в PostgreSQL, ошибка `Session.get()` исправлена, `PATCH` возвращает задачу, 404 для отсутствующей задачи).
- AC-07: Новые зависимости в `pyproject.toml` не добавлены.
