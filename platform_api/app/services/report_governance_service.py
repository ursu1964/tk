from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.domain.reporting.approval_workflow import derive_governance_status
from app.domain.reporting.report_audit_builder import build_generation_audit_events
from app.domain.reporting.report_diagnostics import build_report_diagnostics
from app.domain.reporting.report_quality_rules import run_report_quality_checks
from app.models.report_approval import ReportApproval
from app.models.report_audit_log import ReportAuditLog
from app.models.report_quality_check import ReportQualityCheck
from app.repositories.report_governance_repository import ReportGovernanceRepository
from app.repositories.report_repository import ReportRepository


class ReportGovernanceService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = ReportRepository(db)
        self.gov_repo = ReportGovernanceRepository(db)

    def initialize_governance_for_snapshot(self, snapshot_id: uuid.UUID) -> dict | None:
        snapshot = self.repo.get_snapshot_by_id(snapshot_id)
        if snapshot is None:
            return None

        report = snapshot.payload
        existing_audit = self.gov_repo.list_audit_by_snapshot(snapshot.id)
        existing_quality = self.gov_repo.list_quality_checks_by_snapshot(snapshot.id)
        approval = self.gov_repo.get_approval_by_snapshot(snapshot.id)

        if not any(row.event_type == "report_generated" for row in existing_audit):
            audit_rows = build_generation_audit_events(
                snapshot_id=str(snapshot.id),
                actor=snapshot.generated_by,
                report_type=snapshot.report_type,
                preset=((report.get("window") or {}).get("preset") if isinstance(report, dict) else None),
            )
            self.gov_repo.add_audit_events(
                [
                    ReportAuditLog(
                        snapshot_id=snapshot.id,
                        event_type=row["event_type"],
                        actor=row.get("actor"),
                        details=row.get("details", {}),
                        note=row.get("note"),
                    )
                    for row in audit_rows
                ]
            )

        if not existing_quality:
            quality_rows = run_report_quality_checks(report=report)
            quality_models = [ReportQualityCheck(snapshot_id=snapshot.id, **row) for row in quality_rows]
            self.gov_repo.add_quality_checks(quality_models)

        governance = derive_governance_status(
            quality_checks=[
                {
                    "check_code": row.check_code,
                    "severity": row.severity,
                    "status": row.status,
                    "message": row.message,
                }
                for row in self.gov_repo.list_quality_checks_by_snapshot(snapshot.id)
            ]
        )

        if approval is None:
            state = "review_required" if governance["approval_required"] else "draft"
            approval = self.gov_repo.ensure_approval_record(
                ReportApproval(snapshot_id=snapshot.id, state=state)
            )

        return self.get_governance(snapshot.id)

    def get_governance(self, snapshot_id: uuid.UUID) -> dict | None:
        snapshot = self.repo.get_snapshot_by_id(snapshot_id)
        if snapshot is None:
            return None

        audit_rows = self.gov_repo.list_audit_by_snapshot(snapshot.id)
        quality_rows = self.gov_repo.list_quality_checks_by_snapshot(snapshot.id)
        approval = self.gov_repo.get_approval_by_snapshot(snapshot.id)

        quality_payload = [
            {
                "check_code": row.check_code,
                "severity": row.severity,
                "status": row.status,
                "message": row.message,
            }
            for row in quality_rows
        ]
        governance = derive_governance_status(quality_checks=quality_payload)
        diagnostics = build_report_diagnostics(report=snapshot.payload)

        return {
            "overall_quality": governance["overall_quality"],
            "release_ready": governance["release_ready"],
            "approval_required": governance["approval_required"],
            "audit_trail": [
                {
                    "id": str(row.id),
                    "event_type": row.event_type,
                    "actor": row.actor,
                    "event_at": row.event_at.isoformat(),
                    "note": row.note,
                }
                for row in audit_rows
            ],
            "quality_checks": quality_payload,
            "diagnostics": diagnostics,
            "approval": {
                "state": approval.state,
                "reviewer": approval.reviewer,
                "reviewed_at": approval.reviewed_at.isoformat() if approval and approval.reviewed_at else None,
                "review_note": approval.review_note,
            }
            if approval
            else None,
        }

    def set_approval_state(
        self,
        *,
        snapshot_id: uuid.UUID,
        state: str,
        reviewer: str | None,
        review_note: str | None,
    ) -> dict | None:
        snapshot = self.repo.get_snapshot_by_id(snapshot_id)
        if snapshot is None:
            return None

        approval = self.gov_repo.get_approval_by_snapshot(snapshot_id)
        if approval is None:
            approval = self.gov_repo.ensure_approval_record(ReportApproval(snapshot_id=snapshot_id, state=state))

        approval.state = state
        approval.reviewer = reviewer
        approval.review_note = review_note
        approval.reviewed_at = datetime.now(timezone.utc)

        self.db.add(approval)
        self.db.commit()
        self.db.refresh(approval)

        self.gov_repo.add_audit_events(
            [
                ReportAuditLog(
                    snapshot_id=snapshot_id,
                    event_type="approval_state_changed",
                    actor=reviewer,
                    details={"state": state},
                    note=review_note,
                )
            ]
        )

        return self.get_governance(snapshot_id)
