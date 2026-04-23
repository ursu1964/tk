from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.autonomy_action_event import AutonomyActionEvent
from app.models.autonomy_approval_request import AutonomyApprovalRequest
from app.models.incident import Incident
from app.models.metrics_timeseries import MetricsTimeseries
from app.models.simulation_run import SimulationRun
from app.models.tenant import Tenant


class TenantRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list(self) -> list[Tenant]:
        stmt = select(Tenant).order_by(Tenant.display_name.asc(), Tenant.tenant_id.asc())
        return list(self.db.execute(stmt).scalars().all())

    def get(self, tenant_id: str) -> Tenant | None:
        return self.db.get(Tenant, tenant_id)

    def upsert(self, row: Tenant) -> Tenant:
        existing = self.get(row.tenant_id)
        if existing is None:
            self.db.add(row)
            self.db.commit()
            self.db.refresh(row)
            return row

        existing.display_name = row.display_name
        existing.environment = row.environment
        existing.status = row.status
        existing.config = row.config
        existing.notes = row.notes
        self.db.add(existing)
        self.db.commit()
        self.db.refresh(existing)
        return existing

    def summary(self, tenant_id: str) -> dict | None:
        tenant = self.get(tenant_id)
        if tenant is None:
            return None

        incident_count = int(
            self.db.execute(select(func.count(Incident.sys_id)).where(Incident.tenant_id == tenant_id)).scalar() or 0
        )
        active_incident_count = int(
            self.db.execute(
                select(func.count(Incident.sys_id)).where(
                    Incident.tenant_id == tenant_id,
                    Incident.active.is_(True),
                )
            ).scalar()
            or 0
        )
        metric_count = int(
            self.db.execute(
                select(func.count(MetricsTimeseries.id)).where(MetricsTimeseries.tenant_id == tenant_id)
            ).scalar()
            or 0
        )
        approval_count = int(
            self.db.execute(
                select(func.count(AutonomyApprovalRequest.id)).where(AutonomyApprovalRequest.tenant_id == tenant_id)
            ).scalar()
            or 0
        )
        action_event_count = int(
            self.db.execute(
                select(func.count(AutonomyActionEvent.id)).where(AutonomyActionEvent.tenant_id == tenant_id)
            ).scalar()
            or 0
        )
        simulation_run_count = int(
            self.db.execute(
                select(func.count(SimulationRun.id)).where(SimulationRun.tenant_id == tenant_id)
            ).scalar()
            or 0
        )

        return {
            "tenant_id": tenant.tenant_id,
            "display_name": tenant.display_name,
            "environment": tenant.environment,
            "status": tenant.status,
            "incident_count": incident_count,
            "active_incident_count": active_incident_count,
            "metric_count": metric_count,
            "approval_count": approval_count,
            "action_event_count": action_event_count,
            "simulation_run_count": simulation_run_count,
            "config": tenant.config or {},
        }
