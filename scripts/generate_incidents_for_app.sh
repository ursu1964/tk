#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
COUNT="${1:-6000}"

POSTGRES_USER="${POSTGRES_USER:-sre}"
POSTGRES_PASSWORD="${POSTGRES_PASSWORD:-change-me}"
POSTGRES_DB="${POSTGRES_DB:-sre}"

if ! command -v docker >/dev/null 2>&1 || ! docker compose version >/dev/null 2>&1; then
  echo "docker compose is required for this script" >&2
  exit 1
fi

cd "$ROOT_DIR"
docker compose up -d db >/dev/null
docker compose run --rm --no-deps --build \
  backend \
  uv run python scripts/generate_incidents_6000.py \
  --count "$COUNT" \
  --database-url "postgresql://${POSTGRES_USER}:${POSTGRES_PASSWORD}@db:5432/${POSTGRES_DB}"
