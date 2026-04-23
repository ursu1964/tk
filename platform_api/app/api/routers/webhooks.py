from __future__ import annotations

from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.api.dependencies import get_db
from app.schemas.webhooks import AgentExecutionWebhookRead, AgentExecutionWebhookRequest
from app.services.webhook_execution_service import WebhookExecutionService

router = APIRouter(prefix="/webhooks", tags=["webhooks"])


@router.post("/agent-execution", response_model=AgentExecutionWebhookRead)
def agent_execution_webhook(
    payload: AgentExecutionWebhookRequest,
    request: Request,
    db: Session = Depends(get_db),
) -> AgentExecutionWebhookRead:
    service = WebhookExecutionService(db)
    data = payload.model_dump()
    data["trace_context"] = {
        "request_id": getattr(request.state, "request_id", None),
        "correlation_id": getattr(request.state, "correlation_id", None),
    }
    result = service.execute(data)
    return AgentExecutionWebhookRead(**result)
