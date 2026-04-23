from __future__ import annotations

from sqlalchemy.orm import Session

from app.config import settings
from app.repositories.autonomy_repository import AutonomyRepository
from app.schemas.orchestration import AlertImportRequest, CommandInterpretRequest
from app.temporal.client import (
    TemporalUnavailableError,
    signal_workflow_sync,
    start_workflow,
    temporal_ready,
)


class OrchestrationService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.autonomy_repo = AutonomyRepository(db)

    def interpret_command(self, text: str) -> dict:
        lowered = text.lower()
        if "chaos" in lowered:
            intent = "check_chaos"
        elif "run analytics" in lowered or "analytics" in lowered:
            intent = "run_analytics"
        elif "simulate" in lowered or "outage" in lowered:
            intent = "simulate_outage"
        elif "approve" in lowered:
            intent = "approve_action"
        else:
            intent = "unknown"

        return {
            "intent": intent,
            "target": None,
            "scope": None,
            "risk_level": "low",
            "requires_approval": intent in {"simulate_outage", "approve_action"},
            "raw_text": text,
        }

    async def start_alert_workflow(self, payload: AlertImportRequest) -> dict:
        if not temporal_ready():
            raise TemporalUnavailableError("Temporal is not enabled")

        from app.temporal.workflows.alert_workflow import AlertToIncidentWorkflow

        workflow_id = f"alert-{payload.correlation_id}"
        alert = payload.model_dump()
        alert.setdefault("workflow_id", workflow_id)
        return await start_workflow(AlertToIncidentWorkflow.run, alert, workflow_id=workflow_id)

    async def start_voice_workflow(self, payload: dict) -> dict:
        if not temporal_ready():
            raise TemporalUnavailableError("Temporal is not enabled")

        from app.temporal.workflows.voice_workflow import VoiceCommandWorkflow

        workflow_id = f"voice-{payload.get('request_id')}"
        payload.setdefault("workflow_id", workflow_id)
        return await start_workflow(VoiceCommandWorkflow.run, payload, workflow_id=workflow_id)

    def list_pending_approvals(self) -> list[dict]:
        approvals = self.autonomy_repo.list_pending_approvals()
        return [
            {
                "id": str(item.id),
                "action": item.action,
                "risk": item.risk,
                "status": item.status,
                "reason": item.reason,
                "decided_by": item.decided_by,
                "decision_note": item.decision_note,
                "created_at": item.created_at.isoformat(),
                "decided_at": item.decided_at.isoformat() if item.decided_at else None,
                "context": item.context,
            }
            for item in approvals
        ]

    def approve_or_reject(self, approval_id, *, approved: bool, actor: str | None, note: str | None) -> dict | None:
        approval = self.autonomy_repo.get_approval(approval_id)
        if approval is None:
            return None

        approval.status = "approved" if approved else "rejected"
        approval.decided_by = actor
        approval.decision_note = note
        approval.context = dict(approval.context or {})
        self.autonomy_repo.save_approval(approval)

        workflow_id = approval.context.get("workflow_id")
        if workflow_id and temporal_ready():
            signal_workflow_sync(
                str(workflow_id),
                "approve" if approved else "reject",
                {"approved": approved, "actor": actor, "note": note},
            )

        return {
            "approval_id": str(approval.id),
            "status": approval.status,
            "workflow_id": workflow_id,
        }
