# Platform API

FastAPI control plane for the incident analytics platform.

## Scope

This service owns:

- incident, server, and application APIs
- observability and analytics endpoints
- advisory and simulation orchestration
- event stream persistence
- job queue state transitions
- audit and replay helpers
- trust-layer support endpoints
- cognitive end-to-end demo orchestration and memory capture

## Production Posture

The API is designed for a minimal, explainable production core:

- analytics
- advisory
- digital twin validation
- audit/replay
- human approval before execution

Shadow MARL and swarm support exist, but they are not the primary production path.

## Cognitive Demo

The API exposes a local cognitive run endpoint that wires:

- incident
- graph
- GNN
- hybrid reasoning
- RL/swarm planning
- simulation
- memory
- retraining

Run it with `POST /cognitive/run` and inspect the stored run state with `GET /cognitive/memory`.

## Observability First

The cognitive pipeline emits structured observability events and lightweight metrics through the backend core layer.

Local monitoring stack:

```bash
docker compose --profile observability up --build
```

Prometheus:

- `http://localhost:9090`

Grafana:

- `http://localhost:3001`

## Schema Authority

The active runtime schema is the SQLAlchemy model set in `app/models/` plus the Alembic migrations in `alembic/`.

The separate `sql/migrations/` tree is a normalized PostgreSQL design reference and should not be treated as runtime schema unless the service is explicitly reworked to use it.

## Development Notes

- Prefer queue-driven work over synchronous orchestration.
- Keep new events in the core catalog unless they are genuinely production-worthy.
- Use the runbook and replay surfaces when changing operator-visible behavior.
