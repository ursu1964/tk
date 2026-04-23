#!/usr/bin/env bash

set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ENV_FILE="${1:-.env}"

if [[ ! -f "$ENV_FILE" ]]; then
  ENV_FILE="$ROOT_DIR/$ENV_FILE"
fi

if [[ ! -f "$ENV_FILE" ]]; then
  echo "Environment file not found: $ENV_FILE" >&2
  exit 1
fi

set -a
. "$ENV_FILE"
set +a

COMPOSE_FILE="$ROOT_DIR/docker-compose.yml"

echo "Using environment file: $ENV_FILE"
echo "Bringing up database, backend, and frontend"
docker compose --env-file "$ENV_FILE" -f "$COMPOSE_FILE" up -d --build db backend frontend

echo "Waiting for backend health"
backend_ready=0
for _ in $(seq 1 60); do
  if docker compose --env-file "$ENV_FILE" -f "$COMPOSE_FILE" exec -T backend \
    python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health/live').read()" >/dev/null 2>&1; then
    backend_ready=1
    break
  fi
  sleep 2
done

if [[ "$backend_ready" -ne 1 ]]; then
  echo "Backend did not become healthy in time" >&2
  docker compose --env-file "$ENV_FILE" -f "$COMPOSE_FILE" logs backend >&2 || true
  exit 1
fi

echo "Running database migrations"
docker compose --env-file "$ENV_FILE" -f "$COMPOSE_FILE" exec -T backend alembic upgrade head

echo "Starting workers"
docker compose --env-file "$ENV_FILE" -f "$COMPOSE_FILE" up -d --build analytics-worker outbound-worker

echo "Deployment complete"
docker compose --env-file "$ENV_FILE" -f "$COMPOSE_FILE" ps
