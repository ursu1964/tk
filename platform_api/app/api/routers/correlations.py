from __future__ import annotations

import uuid
from datetime import datetime

from fastapi import APIRouter, Depends, Query
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_db
from app.schemas.correlation import CorrelationListRead, IncidentCorrelationRead
from app.services.correlation_service import CorrelationService

router = APIRouter(prefix="/correlations", tags=["correlations"])


@router.get("", response_model=CorrelationListRead)
def list_correlations(
    limit: int = Query(default=50, ge=1, le=200),
    confidence_min: float = Query(default=0.0, ge=0.0, le=1.0),
    entity: str | None = Query(default=None),
    start_at: datetime | None = Query(default=None),
    end_at: datetime | None = Query(default=None),
    db: Session = Depends(get_db),
) -> CorrelationListRead:
    service = CorrelationService(db)
    return CorrelationListRead.model_validate(
        service.list_correlations(
            limit=limit,
            confidence_min=confidence_min,
            entity=entity,
            start_at=start_at,
            end_at=end_at,
        )
    )


@router.get("/incidents/{incident_id}", response_model=IncidentCorrelationRead)
def get_incident_correlations(
    incident_id: uuid.UUID,
    db: Session = Depends(get_db),
) -> IncidentCorrelationRead:
    service = CorrelationService(db)
    result = service.get_incident_correlations(incident_id)
    if not result:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Incident not found")
    return IncidentCorrelationRead.model_validate(result)
