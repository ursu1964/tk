from __future__ import annotations

from datetime import datetime, timezone

from app.core.database import SessionLocal
from app.models.autonomy_approval_request import AutonomyApprovalRequest
from app.repositories.autonomy_repository import AutonomyRepository
from app.services.autonomy_service import AutonomyService


def run_autonomy(payload: dict) -> dict:
    db = SessionLocal()
    try:
        service = AutonomyService(db)
        dashboard = service.evaluate_decisions()
        decisions = dashboard.get("decisions", [])
        selected = next((item for item in decisions if item.get("status") == "approved"), None)
        if selected is None and decisions:
            selected = decisions[0]
        if selected is None:
            selected = {
                "action": "NOOP",
                "label": "No operation",
                "risk": "low",
                "status": "approved",
                "policy_result": True,
                "reason": "No action proposed.",
            }
        selected["payload"] = payload
        return selected
    finally:
        db.close()


def create_approval_request(payload: dict) -> dict:
    db = SessionLocal()
    try:
        repo = AutonomyRepository(db)
        proposal = payload.get("proposal", payload)
        workflow_id = payload.get("workflow_id")
        context = dict(payload.get("context", {}))
        if workflow_id:
            context["workflow_id"] = workflow_id

        row = repo.create_approval(
            AutonomyApprovalRequest(
                action=str(proposal.get("action", "NOOP")),
                risk=str(proposal.get("risk", "low")),
                context=context,
                status="pending",
                reason=str(proposal.get("reason", "Approval required.")),
            )
        )
        return {
            "approval_id": str(row.id),
            "workflow_id": workflow_id,
            "status": row.status,
        }
    finally:
        db.close()


def record_approval_decision(payload: dict) -> dict:
    db = SessionLocal()
    try:
        repo = AutonomyRepository(db)
        approval_id = payload["approval_id"]
        approval = repo.get_approval(approval_id)
        if approval is None:
            return {"status": "not_found", "approval_id": str(approval_id)}

        approved = bool(payload.get("approved", False))
        approval.status = "approved" if approved else "rejected"
        approval.decided_by = payload.get("actor")
        approval.decision_note = payload.get("note")
        approval.decided_at = datetime.now(timezone.utc)
        repo.save_approval(approval)
        return {
            "status": approval.status,
            "approval_id": str(approval.id),
        }
    finally:
        db.close()
