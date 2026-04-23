from __future__ import annotations

from datetime import datetime, timezone
import json
from contextlib import contextmanager
from typing import Any, Iterator

from app.core.logging import get_logger

logger = get_logger("cognitive.observability")


def log_event(event: str, **data: Any) -> None:
    logger.info(json.dumps({"event": event, **data}, sort_keys=True, default=str))


@contextmanager
def traced_span(name: str, **data: Any) -> Iterator[None]:
    log_event(f"{name}.start", **data)
    try:
        yield
    except Exception as exc:
        log_event(f"{name}.error", error=str(exc), **data)
        raise
    else:
        log_event(f"{name}.end", **data)


def record_metric_snapshot(
    db,
    *,
    tenant_id: str,
    metric_name: str,
    value: float,
    dimension: dict[str, Any] | None = None,
    timestamp: datetime | None = None,
) -> dict[str, Any]:
    from app.models.metrics_timeseries import MetricsTimeseries

    row = MetricsTimeseries(
        tenant_id=tenant_id,
        metric_name=metric_name,
        value=float(value),
        dimension=dimension or {},
        timestamp=timestamp or datetime.now(timezone.utc),
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return {
        "id": str(row.id),
        "tenant_id": row.tenant_id,
        "metric_name": row.metric_name,
        "value": row.value,
        "dimension": row.dimension,
        "timestamp": row.timestamp.isoformat(),
    }
