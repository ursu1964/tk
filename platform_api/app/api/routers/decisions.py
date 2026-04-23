from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies import get_db, get_tenant_id
from app.schemas.decision import IncidentDecisionRead
from app.services.decision_service import DecisionService

router = APIRouter(prefix="/decision", tags=["decision"])


@router.get("/{incident_id}", response_model=IncidentDecisionRead)
def get_decision(
    incident_id: uuid.UUID,
    db: Session = Depends(get_db),
    tenant_id: str = Depends(get_tenant_id),
) -> IncidentDecisionRead:
    service = DecisionService(db)
    return IncidentDecisionRead.model_validate(service.get_decision(incident_id, tenant_id=tenant_id))
