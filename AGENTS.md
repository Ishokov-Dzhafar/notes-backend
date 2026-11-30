# Notes Backend contributor instructions

## Project and package responsibilities

This portfolio backend uses FastAPI, Pydantic, SQLAlchemy, and PostgreSQL. Tasks are persisted; categories live in process memory. See `README.md` for setup, API behavior, and known limitations.

- `app/main.py`: application creation, lifespan, and router registration.
- `app/api/routes/`: HTTP endpoints and dependency injection.
- `app/db/`: declarative base, database engine, sessions, and session dependency.
- `app/models/`: SQLAlchemy persistence models.
- `app/schemas/`: Pydantic request and response models.
- `tests/`: isolated API regression tests.
- Root `main.py`: compatibility entry point for `uvicorn main:app`.

Declare runtime dependencies in `pyproject.toml` in `project.dependencies` and test tools in `dependency-groups.test`.

Keep ORM models registered before startup creates tables. Read database configuration through `DATABASE_URL`. Startup creates missing tables; schema migrations are not configured.

## Change workflow

1. State assumptions, intended behavior, and a short verification plan. Clarify ambiguous requirements before implementation.
2. Use sub-agents for planning, code writing, and review. Give each writer distinct files to edit.
3. Run `make test` before a refactor to establish the baseline. For bug fixes, add a failing regression test before changing behavior.
4. Make the smallest change that meets the request. Match existing style and keep changes within the relevant packages. Preserve API paths, statuses, payloads, and persistence behavior during structural refactors; identify bug fixes as explicit behavior changes.
5. Run `make test` after every change. It starts disposable PostgreSQL, runs the full suite, and removes the test container and volume. Resolve introduced failures before continuing, and report any checks that could not run.
6. Review the final diff and report changes, test results, and remaining limitations.

Use isolated SQLite storage for fast API tests and reset process-local category state between cases. `make test` requires Docker running and development dependencies installed; see `README.md` for setup. Its PostgreSQL suite exercises the real session dependency and isolates tables in a temporary schema. Use a disposable test database, never development or production data. Report PostgreSQL integration as unverified if it cannot run; SQLite tests alone do not establish PostgreSQL compatibility.

Preserve the user's staged and uncommitted work, including the Git index. Keep generated caches and virtual environments out of new commits. Use `git` and `gh` for repository operations. Keep project instructions here; obtain permission before changing shared base instructions outside this repository.
