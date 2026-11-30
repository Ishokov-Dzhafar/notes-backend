# Notes Backend

A portfolio backend built with FastAPI, Pydantic, SQLAlchemy, and PostgreSQL. The application exposes task and category endpoints. Tasks use PostgreSQL; categories are stored in a process-local list and disappear when the application restarts. Separate server workers do not share categories.

## Package structure

```text
app/
  main.py                 # Application, lifespan, and router registration
  api/routes/             # Task and category HTTP endpoints
  db/                     # Declarative base, engine, and database sessions
  models/                 # SQLAlchemy persistence models
  schemas/                # Pydantic request and response models
tests/                    # Isolated API regression tests
main.py                   # Compatibility entry point
AGENTS.md                 # Project conventions for contributors and agents
```

## Setup

From the project directory:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -e . --group test
```

Use Python 3.11 or newer. Runtime dependencies are declared in `pyproject.toml`; the `test` dependency group adds pytest and HTTPX. For runtime installation, run `.venv/bin/python -m pip install .`.

Start a PostgreSQL database and set its connection URL before launching the application:

```bash
export DATABASE_URL='postgresql+psycopg://postgres:admin@127.0.0.1:15432/postgres'
.venv/bin/python -m uvicorn app.main:app --reload
```

The URL above is also the existing local-development default when `DATABASE_URL` is unset. Use your own credentials and database address as appropriate. The application creates missing tables during startup; it does not run migrations or update existing table schemas.

The compatibility command `.venv/bin/python -m uvicorn main:app --reload` also works. Interactive API documentation is available at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

## API behavior

| Endpoint | Current behavior |
| --- | --- |
| `GET /tasks` | Returns stored tasks. |
| `POST /tasks` | Creates a task and returns it with status 201. |
| `PATCH /tasks/{task_id}` | Registered, but affected by the task lookup bug below. |
| `DELETE /tasks/{task_id}` | Registered, but affected by the task lookup bug below. |
| `GET /categories` | Returns the current process's categories. |
| `POST /categories` | Creates a category and returns JSON `null` with status 201. |
| `PATCH /categories/{id}` | Updates a matching category and returns JSON `null` with status 200. |
| `DELETE /categories/{id}` | Removes a matching category and returns an empty response with status 204. |

Category updates and deletions silently succeed when the ID is absent. Successful task PATCH handlers return JSON `null` rather than an updated task.

### Known limitations

The package refactor preserves the existing task lookup bug: `Session.get()` receives a SQL expression instead of the task's primary-key value. Task PATCH and DELETE therefore do not work reliably. DELETE also has no missing-task handling. These require a separate behavior change and regression tests.

Categories are not persisted, and no database migration system is configured.

## Tests

With Docker running and the `test` dependency group installed in `.venv`, run:

```bash
make test
```

This starts a disposable PostgreSQL 19 container on an available localhost port, waits for readiness, and runs the complete SQLite and PostgreSQL suite. The container and its data volume are removed on success, failure, or interruption. A failed test makes the command fail. The first run downloads the Docker image if needed; your development database is untouched.

Run `make test` before refactoring and after every change. For a quick SQLite-only check:

```bash
.venv/bin/python -m pytest -q
```

The quick check explicitly skips PostgreSQL integration tests.

### PostgreSQL integration

Run PostgreSQL integration tests for changes to persistence models, database configuration, startup table creation, or database-backed routes. They use psycopg and the real database session dependency to verify startup table creation, task insertion, committed data visible from a separate connection, and task retrieval.

`make test` configures `TEST_DATABASE_URL` automatically. To use an existing dedicated test database instead, set `TEST_DATABASE_URL` and run `.venv/bin/python -m pytest -q --postgres` directly. Keep the PostgreSQL image version in `scripts/test.sh` aligned with your deployment.

`--postgres` runs both suites and fails if `TEST_DATABASE_URL` is missing, uses another driver, or cannot connect. The test account needs permission to create schemas. Each integration test creates a unique schema and removes only that schema afterward; application tables in other schemas are untouched. Always supply a dedicated test database, never development or production data. `DATABASE_URL` remains the application configuration; integration tests use `TEST_DATABASE_URL` instead.
