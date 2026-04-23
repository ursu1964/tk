from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.dependencies import get_db, get_tenant_id
from app.observability.metrics_writer import MetricsWriter
from app.observability.metrics_repository import MetricsRepository
from app.services.observability_service import ObservabilityService
from app.services.prometheus_service import PrometheusService

router = APIRouter(prefix="/metrics", tags=["metrics"])


@router.post("")
def ingest_metrics(
    payload: dict,
    tenant_id: str = Depends(get_tenant_id),
    db: Session = Depends(get_db),
) -> dict:
    writer = MetricsWriter(db)
    for key, value in payload.items():
        if isinstance(value, (int, float)):
            writer.write(
                f"infrastructure.{key}",
                float(value),
                dimension={"source": "metrics-generator"},
                tenant_id=tenant_id,
            )

    service = ObservabilityService(db, tenant_id=tenant_id)
    status = service.get_status()
    return {
        "status": "ingested",
        "payload": payload,
        "observability": status,
    }


@router.get("/status")
def metrics_status(
    tenant_id: str = Depends(get_tenant_id),
    db: Session = Depends(get_db),
) -> dict:
    service = ObservabilityService(db, tenant_id=tenant_id)
    return service.get_status()


@router.get("/live")
def live_metrics() -> dict:
    service = PrometheusService()
    return service.live_metrics()


@router.get("/series/{metric_name}")
def metric_series(
    metric_name: str,
    limit: int = Query(default=50, ge=1, le=500),
    tenant_id: str = Depends(get_tenant_id),
    db: Session = Depends(get_db),
) -> dict:
    repo = MetricsRepository(db)
    rows = repo.get_series(metric_name, limit=limit, tenant_id=tenant_id)
    return {
        "metric_name": metric_name,
        "series": [
            {
                "timestamp": row["timestamp"].isoformat() if row.get("timestamp") else None,
                "value": float(row["value"]),
                "dimension": row.get("dimension") or {},
            }
            for row in rows
        ],
    }
