#!/usr/bin/env bash
# Contrato de verificación (plugin code). Verbo no implementado: sale 0.
set -euo pipefail
cd "$(dirname "$0")/../.."

# Los tests de integración (tests/conftest.py) piden un PostgreSQL de prueba; sin Docker se saltan.
base_de_prueba() {
  [ -n "${CHURN_TEST_DATABASE_URL:-}" ] && return 0
  command -v docker >/dev/null && docker info >/dev/null 2>&1 || return 0
  docker start churnalismo-test-db >/dev/null 2>&1 || docker run -d --name churnalismo-test-db \
    -e POSTGRES_USER=churn -e POSTGRES_PASSWORD=churn -e POSTGRES_DB=churn \
    -p 127.0.0.1:55432:5432 postgres:17-alpine >/dev/null
  for _ in $(seq 1 30); do
    docker exec churnalismo-test-db pg_isready -U churn >/dev/null 2>&1 && return 0
    sleep 1
  done
  echo "la base de prueba no arranca" >&2
  return 1
}

case "${1:-}" in
  test|rapido|humo) base_de_prueba; uv run pytest -q ;;
  *) exit 0 ;;
esac
