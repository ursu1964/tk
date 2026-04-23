from __future__ import annotations

from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.api.dependencies import get_db
from app.schemas.action_center import AnalysisRunRead, AnalysisRunRequest
from app.services.action_center_service import ActionCenterService

router = APIRouter(prefix="/analysis", tags=["analysis"])


@router.post("/run", response_model=AnalysisRunRead)
def run_analysis(
    payload: AnalysisRunRequest,
    request: Request,
    db: Session = Depends(get_db),
) -> AnalysisRunRead:
    service = ActionCenterService(db)
    data = payload.model_dump()
    data["trace_context"] = {
        "request_id": getattr(request.state, "request_id", None),
        "correlation_id": getattr(request.state, "correlation_id", None),
    }
    return AnalysisRunRead(**service.run_analysis(data))
