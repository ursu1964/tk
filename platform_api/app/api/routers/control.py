from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.dependencies import get_db, get_tenant_id
from app.schemas.control import ControlActionRead, ControlExecuteRequest, ControlStatusRead
from app.services.control_service import ControlService

router = APIRouter(prefix="/control", tags=["control"])


@router.post("/execute", response_model=ControlActionRead)
def execute_control(
    payload: ControlExecuteRequest,
    db: Session = Depends(get_db),
    tenant_id: str = Depends(get_tenant_id),
) -> ControlActionRead:
    service = ControlService(db, tenant_id=tenant_id)
    return ControlActionRead.model_validate(service.execute(payload.model_dump()))


@router.get("/history/{incident_id}", response_model=list[ControlActionRead])
def get_control_history(
    incident_id: uuid.UUID,
    limit: int = 20,
    db: Session = Depends(get_db),
    tenant_id: str = Depends(get_tenant_id),
) -> list[ControlActionRead]:
    service = ControlService(db, tenant_id=tenant_id)
    return [ControlActionRead.model_validate(item) for item in service.history(str(incident_id), limit=limit)]


@router.get("/status/{incident_id}", response_model=ControlStatusRead)
def get_control_status(
    incident_id: uuid.UUID,
    db: Session = Depends(get_db),
    tenant_id: str = Depends(get_tenant_id),
) -> ControlStatusRead:
    service = ControlService(db, tenant_id=tenant_id)
    status = service.status(str(incident_id))
    if status is None:
        raise HTTPException(status_code=404, detail="Control status not found")
    return ControlStatusRead.model_validate(status)
