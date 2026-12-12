# 006: Удаление категории снимает её с задач

- **Type:** Story
- **Blocked by:** [002-create-task-with-category](002-create-task-with-category.md)
- **Spec:** [docs/factory/categorization/spec.md](../docs/factory/categorization/spec.md)

## Behavior

`DELETE /categories/{id}` существующей категории удаляет её, а у всех её задач `category_id` становится `null`; задачи и их прочие поля остаются.

## Edge cases

EC-20, EC-21.

## Acceptance criteria

- Задачи T1, T2 с категорией C; `DELETE /categories/{C.id}` → 204; C нет в `GET /categories`; T1 и T2 есть в `GET /tasks` с `category_id: null`, прочие поля без изменений (EC-20).
- T1 в C1, T2 в C2; `DELETE /categories/{C1.id}` → у T1 `category_id: null`, у T2 по-прежнему `C2.id` (EC-21).
- EC-20 проверяется тестом в SQLite-фикстуре с включёнными внешними ключами; способ обеспечить `ON DELETE SET NULL` выбирает разработчик.
- Перечисленные EC покрыты тестами; `.venv/bin/python -m pytest -q` завершается с кодом 0.
