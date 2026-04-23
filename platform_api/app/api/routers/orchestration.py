from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.dependencies import get_db
from app.schemas.orchestration import (
    AlertImportRequest,
    CommandInterpretRead,
    CommandInterpretRequest,
    VoiceCommandRequest,
    WorkflowStartRead,
)
from app.services.orchestration_service import OrchestrationService
from app.temporal.client import TemporalUnavailableError

router = APIRouter(tags=["orchestration"])


@router.post("/incidents/import-alert", response_model=WorkflowStartRead)
async def import_alert(payload: AlertImportRequest, db: Session = Depends(get_db)) -> WorkflowStartRead:
    service = OrchestrationService(db)
    try:
        result = await service.start_alert_workflow(payload)
    except TemporalUnavailableError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    return WorkflowStartRead(**result, payload=payload.model_dump())


@router.post("/voice/command", response_model=WorkflowStartRead)
async def voice_command(payload: VoiceCommandRequest, db: Session = Depends(get_db)) -> WorkflowStartRead:
    service = OrchestrationService(db)
    try:
        result = await service.start_voice_workflow(payload.model_dump())
    except TemporalUnavailableError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    return WorkflowStartRead(**result, payload=payload.model_dump())


@router.post("/commands/interpret", response_model=CommandInterpretRead)
def interpret_command(payload: CommandInterpretRequest, db: Session = Depends(get_db)) -> CommandInterpretRead:
    service = OrchestrationService(db)
    interpreted = service.interpret_command(payload.text)
    return CommandInterpretRead(**interpreted)
