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
- `agents-workflow.md`: workflow for humans and single-agent sessions. Factory roles must not follow it; their role instructions decide.

Declare runtime dependencies in `pyproject.toml` in `project.dependencies` and test tools in `dependency-groups.test`.

Keep ORM models registered before startup creates tables. Read database configuration through `DATABASE_URL`. Startup creates missing tables; schema migrations are not configured.

## Testing

Use isolated SQLite storage for fast API tests and reset process-local category state between cases.