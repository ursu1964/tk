from __future__ import annotations

import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_db
from app.models.incident import Incident
from app.repositories.incident_repository import IncidentRepository
from app.runtime.ingestion import enqueue_incident_job
from app.schemas.runtime import IncidentIngestCommand, IncidentIngestResult
from app.schemas.incident import IncidentCreate, IncidentDetailRead, IncidentRead
from app.services.incident_detail_service import IncidentDetailService

router = APIRouter(prefix="/incidents", tags=["incidents"])


@router.get("/", response_model=list[IncidentRead])
def list_incidents(
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> list[IncidentRead]:
    repo = IncidentRepository(db)
    incidents = repo.list_incidents(limit=limit, offset=offset)
    return list(incidents)


@router.get("/{incident_id}", response_model=IncidentDetailRead)
def get_incident(
    incident_id: uuid.UUID,
    db: Session = Depends(get_db),
) -> IncidentDetailRead:
    service = IncidentDetailService(db)
    data = service.get_incident_detail(incident_id)
    return IncidentDetailRead.model_validate(data)


@router.post("/", response_model=IncidentRead, status_code=status.HTTP_201_CREATED)
def create_incident(
    payload: IncidentCreate,
    db: Session = Depends(get_db),
) -> IncidentRead:
    repo = IncidentRepository(db)

    existing = repo.get_by_number(payload.number)
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Incident number already exists: {payload.number}",
        )

    now = datetime.now(timezone.utc)
    incident = Incident(
        number=payload.number,
        category=payload.category,
        subcategory=payload.subcategory,
        cmdb_ci=payload.cmdb_ci,
        state=payload.state,
        incident_state=payload.incident_state,
        active=payload.active,
        reopen_count=payload.reopen_count,
        impact=payload.impact,
        urgency=payload.urgency,
        priority=payload.priority,
        short_description=payload.short_description,
        description=payload.description,
        opened_at=payload.opened_at,
        resolved_at=payload.resolved_at,
        closed_at=payload.closed_at,
        correlation_id=payload.correlation_id,
        u_alert_id=payload.u_alert_id,
        u_source_system=payload.u_source_system,
        sys_created_on=now,
        sys_updated_on=now,
        sys_created_by="local_api",
        sys_updated_by="local_api",
    )
    created = repo.create(incident)
    return IncidentRead.model_validate(created)


@router.post("/ingest", response_model=IncidentIngestResult)
def ingest_incident(
    payload: IncidentIngestCommand,
    db: Session = Depends(get_db),
) -> IncidentIngestResult:
    job_id = enqueue_incident_job(
        db,
        incident_id=payload.incident_id,
        tenant_id=payload.tenant_id,
        environment=payload.environment,
        priority=payload.priority,
        context=payload.context,
        trace_context=payload.trace_context,
        request_id=payload.request_id,
        correlation_id=payload.correlation_id,
    )
    return IncidentIngestResult(job_id=str(job_id), status="queued")
