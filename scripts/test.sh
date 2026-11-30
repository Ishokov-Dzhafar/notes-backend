#!/bin/sh
set -eu

cd "$(dirname "$0")/.."
test -x .venv/bin/python || { echo 'Create .venv and install the test dependency group from pyproject.toml first.' >&2; exit 1; }
docker info >/dev/null

container="notes-backend-test-$(date +%s)-$$"
cleanup() {
    result=$?
    trap - EXIT HUP INT TERM
    if ! docker rm --force --volumes "$container" >/dev/null; then
        [ "$result" -ne 0 ] || result=1
    fi
    exit "$result"
}
trap cleanup EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM

echo 'Starting disposable PostgreSQL...'
docker run --detach --name "$container" \
    -e POSTGRES_USER=notes_test -e POSTGRES_PASSWORD=notes_test \
    -e POSTGRES_DB=notes_backend_test \
    -p 127.0.0.1::5432 postgres:19 >/dev/null

attempt=0
until docker exec "$container" pg_isready -h 127.0.0.1 -U notes_test -d notes_backend_test >/dev/null 2>&1; do
    attempt=$((attempt + 1))
    if [ "$attempt" -ge 30 ]; then
        echo 'PostgreSQL did not become ready within 30 attempts.' >&2
        docker logs "$container" >&2
        exit 1
    fi
    sleep 1
done

binding=$(docker port "$container" 5432/tcp)
export TEST_DATABASE_URL="postgresql+psycopg://notes_test:notes_test@127.0.0.1:${binding##*:}/notes_backend_test"
.venv/bin/python -m pytest -q --postgres
