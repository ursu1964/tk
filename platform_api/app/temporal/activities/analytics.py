from __future__ import annotations

from app.core.logging import get_logger
from app.core.database import SessionLocal
from app.observability.metrics_repository import MetricsRepository
from app.observability.metrics_writer import MetricsWriter
from app.services.analytics_service import AnalyticsService
from app.services.observability_service import ObservabilityService

logger = get_logger(__name__)


def run_analytics(payload: dict) -> dict:
    db = SessionLocal()
    try:
        service = AnalyticsService(db)
        summary = service.get_summary()
        writer = MetricsWriter(db)
        writer.write("incident.pressure", float(summary.get("total_pressure", 0) or 0.0))
        writer.write("incident.sla_breaches", float(summary.get("total_sla_breaches", 0) or 0.0))
        return {
            "status": "completed",
            "summary": summary,
            "payload": payload,
        }
    finally:
        db.close()


def get_metrics(payload: dict) -> dict:
    db = SessionLocal()
    try:
        service = ObservabilityService(db)
        status = service.get_status()
        status["payload"] = payload
        return status
    finally:
        db.close()
