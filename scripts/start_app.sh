#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

bash "$ROOT_DIR/scripts/bootstrap_analysis.sh"

if command -v docker >/dev/null 2>&1 && docker compose version >/dev/null 2>&1; then
  cd "$ROOT_DIR"
  docker compose up -d frontend >/dev/null
  echo "App is ready:"
  echo "  http://localhost:8081"
  echo "  http://localhost:8081/#/incident-analysis"
  echo "  http://localhost:8081/#/incidents"
else
  echo "Docker Compose was not available."
  echo "Start the frontend manually from:"
  echo "  cd $ROOT_DIR/frontend"
  echo "  rtk npm run dev"
  echo "Then open:"
  echo "  http://localhost:5173"
fi
