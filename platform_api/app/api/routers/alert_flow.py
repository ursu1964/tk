from __future__ import annotations

from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.api.dependencies import get_db
from app.schemas.action_center import AlertFlowRead, AlertFlowRequest
from app.services.action_center_service import ActionCenterService

router = APIRouter(prefix="/webhooks", tags=["webhooks"])


@router.post("/alert-flow", response_model=AlertFlowRead)
def alert_flow(payload: AlertFlowRequest, request: Request, db: Session = Depends(get_db)) -> AlertFlowRead:
    service = ActionCenterService(db)
    data = payload.model_dump()
    data["trace_context"] = {
        "request_id": getattr(request.state, "request_id", None),
        "correlation_id": getattr(request.state, "correlation_id", None),
    }
    return AlertFlowRead(**service.run_alert_flow(data))
