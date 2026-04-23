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
    trace_context = dict(data.get("trace_context") or {})
    request_id = getattr(request.state, "request_id", None)
    correlation_id = getattr(request.state, "correlation_id", None)
    if request_id:
        trace_context["request_id"] = str(request_id)
    if correlation_id:
        trace_context["correlation_id"] = str(correlation_id)
    data["trace_context"] = trace_context
    return AnalysisRunRead(**service.run_analysis(data))
