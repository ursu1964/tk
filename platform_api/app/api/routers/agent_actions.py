from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.api.dependencies import get_db
from app.core.auth import get_current_principal
from app.schemas.action_center import AgentExecutionRead, AgentExecutionRequest, AgentRollbackRead, AgentRollbackRequest
from app.services.action_center_service import ActionCenterService

router = APIRouter(prefix="/agent", tags=["agent-actions"])


@router.post("/execute", response_model=AgentExecutionRead)
def execute_agent_action(
    payload: AgentExecutionRequest,
    request: Request,
    principal=Depends(get_current_principal),
    db: Session = Depends(get_db),
) -> AgentExecutionRead:
    if principal.role not in {"operator", "manager", "admin"}:
        raise HTTPException(status_code=403, detail="Role cannot execute agent actions")
    service = ActionCenterService(db)
    data = payload.model_dump()
    data["trace_context"] = {
        "request_id": getattr(request.state, "request_id", None),
        "correlation_id": getattr(request.state, "correlation_id", None),
    }
    return AgentExecutionRead(**service.execute(data))


@router.post("/rollback", response_model=AgentRollbackRead)
def rollback_agent_action(
    payload: AgentRollbackRequest,
    request: Request,
    principal=Depends(get_current_principal),
    db: Session = Depends(get_db),
) -> AgentRollbackRead:
    if principal.role not in {"operator", "manager", "admin"}:
        raise HTTPException(status_code=403, detail="Role cannot request rollback")
    service = ActionCenterService(db)
    data = payload.model_dump()
    data["trace_context"] = {
        "request_id": getattr(request.state, "request_id", None),
        "correlation_id": getattr(request.state, "correlation_id", None),
    }
    return AgentRollbackRead(**service.request_rollback(data))
