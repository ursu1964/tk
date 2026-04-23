from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.domain.reporting.distribution_control import next_distribution_state
from app.domain.reporting.override_policy import build_override_record, can_override
from app.domain.reporting.release_policy import evaluate_release_policy
from app.domain.reporting.role_action_gate import get_allowed_actions
from app.models.report_audit_log import ReportAuditLog
from app.models.report_distribution import ReportDistribution
from app.models.report_override import ReportOverride
from app.repositories.report_control_repository import ReportControlRepository
from app.repositories.report_governance_repository import ReportGovernanceRepository
from app.repositories.report_repository import ReportRepository


class ReportControlPlaneService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.snapshot_repo = ReportRepository(db)
        self.gov_repo = ReportGovernanceRepository(db)
        self.control_repo = ReportControlRepository(db)

    def _distribution_payload(self, snapshot_id: uuid.UUID) -> dict:
        distribution = self.control_repo.get_distribution(snapshot_id)
        if distribution is None:
            return {
                "state": "internal_draft",
                "released_by": None,
                "released_at": None,
                "channel": None,
                "note": None,
            }

        return {
            "state": distribution.state,
            "released_by": distribution.released_by,
            "released_at": distribution.released_at.isoformat() if distribution.released_at else None,
            "channel": distribution.channel,
            "note": distribution.note,
        }

    def _governance_payload(self, snapshot_id: uuid.UUID) -> dict:
        governance_service = self.gov_repo
        quality_rows = governance_service.list_quality_checks_by_snapshot(snapshot_id)
        approval_row = governance_service.get_approval_by_snapshot(snapshot_id)

        overall_quality = "pass"
        if any(row.status == "fail" for row in quality_rows):
            overall_quality = "fail"
        elif any(row.status == "warn" for row in quality_rows):
            overall_quality = "warn"

        approval = None
        if approval_row is not None:
            approval = {
                "state": approval_row.state,
                "reviewer": approval_row.reviewer,
                "reviewed_at": approval_row.reviewed_at.isoformat() if approval_row.reviewed_at else None,
                "review_note": approval_row.review_note,
            }

        return {
            "overall_quality": overall_quality,
            "approval": approval,
        }

    def get_control_plane(self, *, snapshot_id: uuid.UUID, role: str) -> dict | None:
        snapshot = self.snapshot_repo.get_snapshot_by_id(snapshot_id)
        if snapshot is None:
            return None

        governance = self._governance_payload(snapshot_id)
        distribution = self._distribution_payload(snapshot_id)
        overrides = self.control_repo.list_overrides(snapshot_id)

        policy_decisions = evaluate_release_policy(
            governance=governance,
            approval=governance.get("approval"),
            distribution=distribution,
        )

        return {
            "role": role,
            "allowed_actions": get_allowed_actions(role),
            "policy_decisions": policy_decisions,
            "distribution": distribution,
            "overrides": [
                {
                    "id": str(item.id),
                    "requested_action": item.requested_action,
                    "actor": item.actor,
                    "policy_code": item.policy_code,
                    "reason": item.reason,
                    "approved": item.approved,
                    "requested_at": item.requested_at.isoformat(),
                }
                for item in overrides
            ],
        }

    def request_release(
        self,
        *,
        snapshot_id: uuid.UUID,
        role: str,
        actor: str | None,
        channel: str | None,
        note: str | None,
    ) -> dict | None:
        current = self.get_control_plane(snapshot_id=snapshot_id, role=role)
        if current is None:
            return None

        if "release" not in set(current["allowed_actions"]):
            return current

        release_decision = next((item for item in current["policy_decisions"] if item["action"] == "release"), None)
        release_allowed = bool(release_decision and release_decision["allowed"])

        distribution = self.control_repo.get_distribution(snapshot_id)
        if distribution is None:
            distribution = self.control_repo.ensure_distribution(
                ReportDistribution(snapshot_id=snapshot_id, state="internal_draft"),
            )

        distribution.state = next_distribution_state(
            current_state=distribution.state,
            requested_action="release",
            release_allowed=release_allowed,
        )

        if distribution.state == "released":
            distribution.released_by = actor
            distribution.released_at = datetime.now(timezone.utc)
            distribution.channel = channel
            distribution.note = note
        elif distribution.state == "blocked":
            distribution.note = note or (release_decision["reason"] if release_decision else "Release blocked.")

        self.control_repo.save_distribution(distribution)

        self.gov_repo.add_audit_events(
            [
                ReportAuditLog(
                    snapshot_id=snapshot_id,
                    event_type="report_release_attempted",
                    actor=actor,
                    details={
                        "role": role,
                        "allowed": release_allowed,
                        "state": distribution.state,
                        "channel": channel,
                    },
                    note=note,
                )
            ]
        )

        return self.get_control_plane(snapshot_id=snapshot_id, role=role)

    def request_override(
        self,
        *,
        snapshot_id: uuid.UUID,
        role: str,
        actor: str | None,
        requested_action: str,
        policy_code: str | None,
        reason: str,
        approved: bool = False,
    ) -> dict | None:
        current = self.get_control_plane(snapshot_id=snapshot_id, role=role)
        if current is None:
            return None

        if "request_override" not in set(current["allowed_actions"]):
            return current

        approved_flag = approved or can_override(role=role)
        record = build_override_record(
            snapshot_id=str(snapshot_id),
            requested_action=requested_action,
            actor=actor,
            policy_code=policy_code,
            reason=reason,
            approved=approved_flag,
        )
        override = self.control_repo.create_override(
            ReportOverride(
                snapshot_id=snapshot_id,
                requested_action=record["requested_action"],
                actor=record["actor"],
                policy_code=record["policy_code"],
                reason=record["reason"],
                approved=record["approved"],
            )
        )

        self.gov_repo.add_audit_events(
            [
                ReportAuditLog(
                    snapshot_id=snapshot_id,
                    event_type="report_override_requested",
                    actor=actor,
                    details={
                        "requested_action": requested_action,
                        "policy_code": policy_code,
                        "approved": override.approved,
                    },
                    note=reason,
                )
            ]
        )

        if override.approved and requested_action == "release":
            distribution = self.control_repo.get_distribution(snapshot_id)
            if distribution is None:
                distribution = self.control_repo.ensure_distribution(
                    ReportDistribution(snapshot_id=snapshot_id, state="internal_draft"),
                )

            distribution.state = "released"
            distribution.released_by = actor
            distribution.released_at = datetime.now(timezone.utc)
            distribution.channel = "override"
            distribution.note = reason
            self.control_repo.save_distribution(distribution)

            self.gov_repo.add_audit_events(
                [
                    ReportAuditLog(
                        snapshot_id=snapshot_id,
                        event_type="report_force_released",
                        actor=actor,
                        details={
                            "requested_action": requested_action,
                            "policy_code": policy_code,
                        },
                        note=reason,
                    )
                ]
            )

        return self.get_control_plane(snapshot_id=snapshot_id, role=role)
