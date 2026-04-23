# Incident Analytics Platform

Local-first incident analytics and operator control platform for a 6,000-ticket, 100-server, 50-application environment.

The production posture is intentionally minimal:

- analytics, correlation, entropy, stability, advisory, digital-twin validation, audit/replay
- shadow MARL only
- swarm offline/lab only
- safe AI facade for RL, swarm, orchestration, simulation, and gating
- no autonomous infra mutation from ML

## What Runs In Production

- Incident ingestion and drill-down
- Server/application correlation and topology
- Entropy and stability analysis
- Advisory recommendations with simulation-first review
- Digital twin validation
- Audit, replay, dead-letter visibility
- Trust-layer operator dashboard
- Shadow-first AI planning surface

## What Is Deferred

- swarm coordination in production
- autonomous MARL execution
- large event catalogs
- complex chaos experiments outside the twin
- autonomous execution without policy validation and rollback

## Repository Layout

```text
incident-analytics/
  frontend/     # React trust-layer control interface
  platform_api/ # FastAPI control plane, services, models, workers
  backend/      # domain, services, repositories, analytics
  middleware/   # BFF/orchestration layer
  platform_api/app/ai/ # shadow-first RL, swarm, orchestration, simulation, safety facade
  shared/       # explicit contracts only
  infra/        # local development and deployment assets
  docs/         # runbooks, ADRs, design notes
  tests/        # cross-cutting tests
```

## Quick Start

1. Copy `.env.example` to `.env` and fill in the local values.
2. Start the stack:

```bash
docker compose up --build
```

3. Open:
- Frontend: `http://localhost:5173`
- API: `http://localhost:8000`
- PostgreSQL: `localhost:5432`

4. The simplest way to start the app is:

```bash
bash scripts/start_app.sh
```

That script bootstraps the data if needed, starts the web UI, and prints the URLs to open.

5. If the ticket queue is empty, bootstrap the incident data once:

```bash
bash scripts/bootstrap_analysis.sh
```

The bootstrap script runs Docker Compose from the repo root, copies the bundled sample CSVs into the backend container, upgrades the backend schema first, then seeds only missing data in the same database the app uses.

## GitHub Deployment Secrets

The GitHub deploy workflows expect these secrets to be configured in the repository or environment settings:

- `DEPLOY_HOST`
- `DEPLOY_USER`
- `DEPLOY_KEY`
- `DEPLOY_PATH`
- `DEPLOY_BACKEND_URL`
- `DEPLOY_PROMETHEUS_URL`
- `DEPLOY_GRAFANA_URL`
- `DEPLOY_ALERTMANAGER_URL` if you use the rollback or verification workflows
- `DEPLOY_REPORTS_URL` if you want the release verification job to check the Reports UI

Add them in GitHub under `Settings -> Secrets and variables -> Actions` or in the selected GitHub Environment. The deploy job uses SSH to pull the repo and run `./scripts/deploy.sh .env.prod`, so `DEPLOY_KEY` should be a private key that can log into the deployment host.

## Cognitive Demo

The end-to-end cognitive path now runs locally through the API and stores its run memory in the existing `agent_memory` table.

Example request:

```bash
POST /cognitive/run
```

Payload shape:

```json
{
  "incident_id": "inc-1",
  "incident_detail": {
    "sys_id": "inc-1",
    "number": "INC001",
    "priority": 1,
    "chaos_score": 0.8
  },
  "context": {
    "priority": 1,
    "chaos_score": 0.8
  },
  "nodes": [
    {"node_id": "server:db", "kind": "server", "features": {"chaos": 0.9}},
    {"node_id": "application:api", "kind": "application", "features": {"chaos": 0.5}}
  ],
  "edges": [
    {"source": "server:db", "target": "application:api", "weight": 0.8}
  ],
  "scenario_code": "cascade_failure",
  "steps": 4,
  "chaos_intensity": 0.8,
  "series": [10, 12, 15, 18]
}
```

To inspect the stored memory:

```bash
GET /cognitive/memory
```

## Observability First

The cognitive pipeline now emits structured observability events and lightweight metrics before any RL training work is expanded.

Local observability stack:

```bash
docker compose --profile observability up --build
```

Available endpoints:

- Prometheus: `http://localhost:9090`
- Grafana: `http://localhost:3001`

## First Run

```bash
git clone <your-repo>
cd ticket-ai-platform
docker compose up --build
```

Then trigger the first analysis request:

```bash
POST /analysis/run
```

## Team Contract

- Frontend shows situation, impact, recommendation, confidence, and consequence.
- Backend owns truth, policy, and persistence.
- Workers execute queued jobs only.
- All non-trivial decisions are logged and replayable.
- JWT auth and RBAC protect privileged actions when enabled.
- Prometheus-backed metrics are available through the API observability layer.

## Start Here

1. Read [`docs/runbooks/production-operations.md`](docs/runbooks/production-operations.md).
2. Review [`platform_api/README.md`](platform_api/README.md) and [`frontend/README.md`](frontend/README.md).
3. Add new features only through a contract first, UI second, worker third flow.
4. Keep AI additions shadow-first unless a policy gate explicitly allows execution.

## User Guide

For a step-by-step usage guide with ticket examples, natural-language prompts, and page-by-page workflows, open [`APPLICATION_GUIDE.md`](APPLICATION_GUIDE.md).
