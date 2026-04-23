from __future__ import annotations

from datetime import datetime, timezone

from app.core.config import settings
from app.core.database import SessionLocal
from app.models.incident import Incident
from app.repositories.incident_repository import IncidentRepository


def _build_incident_number(correlation_id: str) -> str:
    prefix = correlation_id.replace("-", "").upper()[:8] or "TEMPORAL"
    return f"INC-{prefix}"


def import_alert(alert: dict) -> dict:
    db = SessionLocal()
    try:
        repo = IncidentRepository(db)
        tenant_id = str(alert.get("tenant_id") or settings.DEFAULT_TENANT_ID)
        correlation_id = str(alert.get("correlation_id") or alert.get("request_id") or alert.get("id") or "unknown")
        number = alert.get("number") or _build_incident_number(correlation_id)
        existing = repo.get_by_number(number, tenant_id=tenant_id)
        now = datetime.now(timezone.utc)

        if existing is None:
            incident = Incident(
                number=number,
                category="alert",
                subcategory=alert.get("source_system"),
                cmdb_ci=alert.get("service"),
                state="new",
                incident_state="new",
                active=True,
                priority=1 if str(alert.get("severity", "")).lower() in {"critical", "high"} else 2,
                short_description=alert.get("message"),
                description=alert.get("message"),
                opened_at=alert.get("event_time") or now,
                correlation_id=correlation_id,
                u_alert_id=correlation_id,
                u_source_system=alert.get("source_system"),
                tenant_id=tenant_id,
                sys_created_on=now,
                sys_updated_on=now,
                sys_created_by="temporal_workflow",
                sys_updated_by="temporal_workflow",
            )
            created = repo.create(incident)
            return {
                "status": "created",
                "incident_id": str(created.sys_id),
                "number": created.number,
                "correlation_id": correlation_id,
            }

        existing.sys_updated_on = now
        existing.sys_updated_by = "temporal_workflow"
        existing.short_description = existing.short_description or alert.get("message")
        existing.description = existing.description or alert.get("message")
        db.add(existing)
        db.commit()
        db.refresh(existing)
        return {
            "status": "updated",
            "incident_id": str(existing.sys_id),
            "number": existing.number,
            "correlation_id": correlation_id,
        }
    finally:
        db.close()
