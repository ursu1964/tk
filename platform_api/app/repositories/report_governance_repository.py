from __future__ import annotations

import uuid

from sqlalchemy.orm import Session

from app.models.report_approval import ReportApproval
from app.models.report_audit_log import ReportAuditLog
from app.models.report_quality_check import ReportQualityCheck


class ReportGovernanceRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def add_audit_events(self, events: list[ReportAuditLog]) -> None:
        self.db.add_all(events)
        self.db.commit()

    def add_quality_checks(self, checks: list[ReportQualityCheck]) -> None:
        self.db.add_all(checks)
        self.db.commit()

    def ensure_approval_record(self, approval: ReportApproval) -> ReportApproval:
        self.db.add(approval)
        self.db.commit()
        self.db.refresh(approval)
        return approval

    def list_audit_by_snapshot(self, snapshot_id: uuid.UUID) -> list[ReportAuditLog]:
        return (
            self.db.query(ReportAuditLog)
            .filter(ReportAuditLog.snapshot_id == snapshot_id)
            .order_by(ReportAuditLog.event_at.asc())
            .all()
        )

    def list_quality_checks_by_snapshot(self, snapshot_id: uuid.UUID) -> list[ReportQualityCheck]:
        return (
            self.db.query(ReportQualityCheck)
            .filter(ReportQualityCheck.snapshot_id == snapshot_id)
            .order_by(ReportQualityCheck.checked_at.asc())
            .all()
        )

    def get_approval_by_snapshot(self, snapshot_id: uuid.UUID) -> ReportApproval | None:
        return (
            self.db.query(ReportApproval)
            .filter(ReportApproval.snapshot_id == snapshot_id)
            .first()
        )
