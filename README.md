# Incident Analytics Platform

Local-first monorepo for an incident analytics platform with a React frontend, FastAPI middleware, and a Python backend backed by PostgreSQL.

## Repository Layout

```text
incident-analytics/
  frontend/     # React UI, presentation only
  middleware/   # FastAPI API/orchestration layer
  backend/      # domain, services, repositories, analytics
  shared/       # contracts and shared primitives only
  infra/        # local development and database assets
  docs/         # architecture notes and ADRs
  tests/        # end-to-end and cross-cutting tests
```

## Layer Boundaries

- `frontend` renders UI, manages local state, and calls APIs.
- `middleware` handles HTTP, auth, validation, and response shaping.
- `backend` owns business logic, persistence, analytics, forecasting, and reporting.
- `shared` contains only explicit contracts and low-level primitives.

## Local Development

- Use PostgreSQL locally with Docker Compose or a locally running instance.
- Keep each service runnable in watch mode.
- Prefer seed data and repeatable resets over manual setup.

## Start Here

1. Read [`docs/architecture/README.md`](docs/architecture/README.md).
2. Review [`frontend/README.md`](frontend/README.md), [`middleware/README.md`](middleware/README.md), and [`backend/README.md`](backend/README.md).
3. Add the first domain entities in `backend/app/domain/incidents/` and `backend/app/domain/events/`.
