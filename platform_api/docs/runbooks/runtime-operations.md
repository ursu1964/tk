# Runtime Operations Runbook

## Worker Start

```bash
uv run python -c "from app.runtime.workers.analytics_worker import AnalyticsWorker; from app.core.database import SessionLocal; AnalyticsWorker(SessionLocal, 'dev:analytics:P2').run()"
```

## Health Checks

- `GET /health/live`
- `GET /health/ready`
- `GET /health/deps`
- `GET /health/deployment-readiness`
- `GET /health/scale`

## Queue Checks

- `GET /analytics/jobs/{job_id}`
- `POST /analytics/run`

## Recovery

- `POST /reports/outbound-jobs/{outbound_job_id}/recovery?action_type=replay`
- `POST /reports/outbound-jobs/{outbound_job_id}/recovery?action_type=cancel`
- `POST /reports/outbound-jobs/{outbound_job_id}/recovery?action_type=reset_retry`

## Operational Rules

- Keep worker partitions disjoint.
- Keep worker environment aligned with the job environment.
- Terminal failures must be dead-lettered.
- Recovery actions must be audited.
