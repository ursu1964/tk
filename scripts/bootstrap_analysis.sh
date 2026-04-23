#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

if command -v docker >/dev/null 2>&1 && docker compose version >/dev/null 2>&1; then
  cd "$ROOT_DIR"
  docker compose stop backend analytics-worker marl-worker predictive-worker outbound-worker frontend >/dev/null 2>&1 || true
  docker compose up -d db >/dev/null
  docker compose run --rm --no-deps \
    -v "$ROOT_DIR/mock_data:/tmp/bootstrap-analysis:ro" \
    backend uv run python scripts/bootstrap_analysis.py \
    --incidents /tmp/bootstrap-analysis/incidents.csv \
    --servers /tmp/bootstrap-analysis/servers.csv \
    --applications /tmp/bootstrap-analysis/applications.csv \
    --events /tmp/bootstrap-analysis/events.csv
  docker compose up -d --build backend analytics-worker marl-worker predictive-worker outbound-worker frontend >/dev/null
  exit 0
fi

cd "$ROOT_DIR/platform_api"

if [ -x ".venv/bin/python" ]; then
  exec .venv/bin/python scripts/bootstrap_analysis.py "$@"
fi

if command -v uv >/dev/null 2>&1; then
  exec uv run python scripts/bootstrap_analysis.py "$@"
fi

exec python scripts/bootstrap_analysis.py "$@"
