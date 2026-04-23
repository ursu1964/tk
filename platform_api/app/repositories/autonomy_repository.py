from __future__ import annotations

from sqlalchemy.orm import Session

from app.models.autonomy_action_event import AutonomyActionEvent
from app.models.autonomy_approval_request import AutonomyApprovalRequest
from app.models.autonomy_shadow_decision import AutonomyShadowDecision


class AutonomyRepository:
    def __init__(self, db: Session, tenant_id: str | None = None) -> None:
        self.db = db
        self.tenant_id = tenant_id

    def _scope(self, query, model):
        if self.tenant_id:
            return query.filter(model.tenant_id == self.tenant_id)
        return query

    def create_approval(self, row: AutonomyApprovalRequest) -> AutonomyApprovalRequest:
        self.db.add(row)
        self.db.commit()
        self.db.refresh(row)
        return row

    def save_approval(self, row: AutonomyApprovalRequest) -> AutonomyApprovalRequest:
        self.db.add(row)
        self.db.commit()
        self.db.refresh(row)
        return row

    def get_approval(self, approval_id) -> AutonomyApprovalRequest | None:
        query = self.db.query(AutonomyApprovalRequest).filter(AutonomyApprovalRequest.id == approval_id)
        return self._scope(query, AutonomyApprovalRequest).first()

    def list_pending_approvals(self) -> list[AutonomyApprovalRequest]:
        query = self.db.query(AutonomyApprovalRequest).filter(AutonomyApprovalRequest.status == "pending")
        return self._scope(query, AutonomyApprovalRequest).order_by(AutonomyApprovalRequest.created_at.desc()).all()

    def list_recent_approvals(self, limit: int = 50) -> list[AutonomyApprovalRequest]:
        query = self._scope(self.db.query(AutonomyApprovalRequest), AutonomyApprovalRequest)
        return query.order_by(AutonomyApprovalRequest.created_at.desc()).limit(limit).all()

    def create_action_event(self, row: AutonomyActionEvent) -> AutonomyActionEvent:
        self.db.add(row)
        self.db.commit()
        self.db.refresh(row)
        return row

    def list_action_events(self, limit: int = 50) -> list[AutonomyActionEvent]:
        query = self._scope(self.db.query(AutonomyActionEvent), AutonomyActionEvent)
        return query.order_by(AutonomyActionEvent.created_at.desc()).limit(limit).all()

    def create_shadow_decision(self, row: AutonomyShadowDecision) -> AutonomyShadowDecision:
        self.db.add(row)
        self.db.commit()
        self.db.refresh(row)
        return row

    def list_shadow_decisions(self, limit: int = 50) -> list[AutonomyShadowDecision]:
        query = self._scope(self.db.query(AutonomyShadowDecision), AutonomyShadowDecision)
        return query.order_by(AutonomyShadowDecision.created_at.desc()).limit(limit).all()
