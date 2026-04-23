from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.dependencies import get_db
from app.core.config import settings
from app.repositories.analytics_repository import AnalyticsRepository
from app.schemas.analytics import (
    AnalyticsSummary,
    HotspotServerItem,
    EventCorrelationCountItem,
    IncidentPressureItem,
    IncidentPressureSummary,
    IncidentTrendItem,
    PriorityCountItem,
    ServerIncidentCountItem,
    SlaBreachItem,
)
from app.schemas.master_data_imports import (
    ServerApplicationLinkRequest,
    ServerApplicationLinkResult,
)
from app.runtime.partitioning.partition_strategy import build_partition
from app.runtime.queues.base_queue import BaseQueue
from app.services.analytics_service import AnalyticsService
from app.services.cmdb_linker_service import CmdbLinkerService
from app.services.server_application_linker_service import ServerApplicationLinkerService

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.post("/run")
def run_analytics_job(db: Session = Depends(get_db)) -> dict[str, str]:
    queue = BaseQueue(db)
    job_id = queue.enqueue(
        job_type="analytics",
        payload={"scope": "all"},
        partition_key=build_partition(settings.APP_ENV, "analytics", 2),
        environment=settings.APP_ENV,
        priority=2,
    )
    return {"job_id": str(job_id)}


@router.get("/jobs/{job_id}")
def get_analytics_job_status(job_id: uuid.UUID, db: Session = Depends(get_db)) -> dict:
    queue = BaseQueue(db)
    job = queue.get_job(job_id)
    if job is None:
        return {"status": "not_found"}

    return {
        "id": str(job["id"]),
        "job_type": job["job_type"],
        "status": job["status"],
        "priority": job["priority"],
        "partition_key": job["partition_key"],
        "environment": job["environment"],
        "retry_count": job["retry_count"],
        "error_message": job["error_message"],
        "created_at": job["created_at"].isoformat() if job["created_at"] else None,
        "started_at": job["started_at"].isoformat() if job["started_at"] else None,
        "finished_at": job["finished_at"].isoformat() if job["finished_at"] else None,
    }


@router.post("/link/incidents-servers")
def link_incidents_to_servers(db: Session = Depends(get_db)) -> dict[str, int]:
    service = CmdbLinkerService(db)
    return service.link_incidents_to_servers()


@router.post("/link/events-servers")
def link_events_to_servers(db: Session = Depends(get_db)) -> dict[str, int]:
    service = CmdbLinkerService(db)
    return service.link_events_to_servers()


@router.post("/link/servers-applications", response_model=ServerApplicationLinkResult)
def link_servers_applications(
    payload: ServerApplicationLinkRequest,
    db: Session = Depends(get_db),
) -> ServerApplicationLinkResult:
    service = ServerApplicationLinkerService(db)
    result = service.link_from_csv(payload.file_path)
    return ServerApplicationLinkResult(file_path=payload.file_path, **result)


@router.get("/summary", response_model=AnalyticsSummary)
def get_analytics_summary(db: Session = Depends(get_db)) -> AnalyticsSummary:
    repo = AnalyticsRepository(db)
    service = AnalyticsService(repo)
    result = service.get_summary()

    return AnalyticsSummary(
        total_open_incidents=result["total_open_incidents"],
        total_sla_breaches=result["total_sla_breaches"],
        total_pressure=result["total_pressure"],
        top_hotspot_server=result["top_hotspot_server"],
        incidents_last_7_buckets=[
            IncidentTrendItem(**item) for item in result["incidents_last_7_buckets"]
        ],
        pressure_breakdown=[
            IncidentPressureItem(**item) for item in result["pressure_breakdown"]
        ],
        hotspot_servers=[
            HotspotServerItem(**item) for item in result["hotspot_servers"]
        ],
    )


@router.get("/incidents/by-priority", response_model=list[PriorityCountItem])
def get_incident_counts_by_priority(db: Session = Depends(get_db)) -> list[PriorityCountItem]:
    repo = AnalyticsRepository(db)
    rows = repo.incident_counts_by_priority()
    return [
        PriorityCountItem(priority=row.priority, incident_count=row.incident_count)
        for row in rows
    ]


@router.get("/incidents/by-server", response_model=list[ServerIncidentCountItem])
def get_incident_counts_by_server(db: Session = Depends(get_db)) -> list[ServerIncidentCountItem]:
    repo = AnalyticsRepository(db)
    rows = repo.incident_counts_by_server()
    return [
        ServerIncidentCountItem(
            server_id=str(row.id),
            hostname=row.hostname,
            incident_count=row.incident_count,
        )
        for row in rows
    ]


@router.get("/events/correlation-counts", response_model=list[EventCorrelationCountItem])
def get_event_correlation_counts(db: Session = Depends(get_db)) -> list[EventCorrelationCountItem]:
    repo = AnalyticsRepository(db)
    rows = repo.event_correlation_counts()
    return [
        EventCorrelationCountItem(
            correlation_id=row.correlation_id,
            linked_incident_count=row.linked_incident_count,
            linked_event_count=row.linked_event_count,
        )
        for row in rows
    ]


@router.get("/sla-breaches", response_model=list[SlaBreachItem])
def get_sla_breaches(
    limit: int = Query(default=100, ge=1, le=1000),
    db: Session = Depends(get_db),
) -> list[SlaBreachItem]:
    repo = AnalyticsRepository(db)
    rows = repo.get_sla_breaches(limit=limit)
    return [
        SlaBreachItem(
            incident_id=str(row.sys_id),
            number=row.number,
            state=row.state,
            priority=row.priority,
            opened_at=row.opened_at,
            sla_due=row.sla_due,
            minutes_past_sla=int(row.minutes_past_sla or 0),
        )
        for row in rows
    ]


@router.get("/incident-pressure", response_model=IncidentPressureSummary)
def get_incident_pressure(db: Session = Depends(get_db)) -> IncidentPressureSummary:
    repo = AnalyticsRepository(db)
    service = AnalyticsService(repo)
    result = service.get_incident_pressure_summary()
    return IncidentPressureSummary(
        total_pressure=result["total_pressure"],
        breakdown=[
            IncidentPressureItem(**item) for item in result["breakdown"]
        ],
    )


@router.get("/hotspot-servers", response_model=list[HotspotServerItem])
def get_hotspot_servers(
    limit: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
) -> list[HotspotServerItem]:
    repo = AnalyticsRepository(db)
    service = AnalyticsService(repo)
    rows = service.get_hotspot_servers(limit=limit)
    return [HotspotServerItem(**row) for row in rows]


@router.get("/incidents-over-time", response_model=list[IncidentTrendItem])
def get_incidents_over_time(
    bucket: str = Query(default="day"),
    limit: int = Query(default=90, ge=1, le=365),
    db: Session = Depends(get_db),
) -> list[IncidentTrendItem]:
    repo = AnalyticsRepository(db)
    rows = repo.incidents_over_time(bucket=bucket, limit=limit)
    return [
        IncidentTrendItem(
            bucket_start=row.bucket_start,
            incident_count=row.incident_count,
        )
        for row in rows
    ]
