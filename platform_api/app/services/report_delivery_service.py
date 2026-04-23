from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.domain.reporting.delivery_routing import build_delivery_matrix
from app.domain.reporting.delivery_state_machine import next_delivery_state
from app.domain.reporting.delivery_traceability import build_traceability_summary
from app.domain.reporting.release_history_builder import build_release_entry
from app.models.report_delivery_log import ReportDeliveryLog
from app.models.report_release_log import ReportReleaseLog
from app.repositories.report_delivery_repository import ReportDeliveryRepository
from app.repositories.report_repository import ReportRepository


class ReportDeliveryService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = ReportRepository(db)
        self.delivery_repo = ReportDeliveryRepository(db)

    def get_delivery_plane(self, snapshot_id: uuid.UUID) -> dict | None:
        snapshot = self.repo.get_snapshot_by_id(snapshot_id)
        if snapshot is None:
            return None

        channels = self.delivery_repo.list_channels()
        groups = self.delivery_repo.list_groups()
        delivery_logs = self.delivery_repo.list_delivery_logs(snapshot.id)
        release_logs = self.delivery_repo.list_release_logs(snapshot.id)

        delivery_log_payload = [
            {
                "id": str(item.id),
                "channel_code": item.channel_code,
                "group_code": item.group_code,
                "delivery_state": item.delivery_state,
                "actor": item.actor,
                "attempted_at": item.attempted_at.isoformat(),
                "delivered_at": item.delivered_at.isoformat() if item.delivered_at else None,
                "note": item.note,
            }
            for item in delivery_logs
        ]

        release_log_payload = [
            {
                "id": str(item.id),
                "actor": item.actor,
                "release_state": item.release_state,
                "channel_codes": item.channel_codes,
                "group_codes": item.group_codes,
                "released_at": item.released_at.isoformat(),
                "note": item.note,
            }
            for item in release_logs
        ]

        return {
            "available_channels": [
                {
                    "channel_code": item.channel_code,
                    "display_name": item.display_name,
                    "enabled": item.enabled,
                }
                for item in channels
            ],
            "recipient_groups": [
                {
                    "group_code": item.group_code,
                    "display_name": item.display_name,
                    "enabled": item.enabled,
                    "allowed_channels": item.allowed_channels,
                }
                for item in groups
            ],
            "delivery_logs": delivery_log_payload,
            "release_history": release_log_payload,
            "traceability_summary": build_traceability_summary(
                delivery_logs=delivery_log_payload,
                release_logs=release_log_payload,
            ),
        }

    def release_to_targets(
        self,
        *,
        snapshot_id: uuid.UUID,
        actor: str | None,
        channel_codes: list[str],
        group_codes: list[str],
        note: str | None,
    ) -> dict | None:
        snapshot = self.repo.get_snapshot_by_id(snapshot_id)
        if snapshot is None:
            return None

        channels = self.delivery_repo.list_channels()
        groups = self.delivery_repo.list_groups()

        channel_payload = [
            {
                "channel_code": item.channel_code,
                "enabled": item.enabled,
            }
            for item in channels
            if item.channel_code in channel_codes
        ]

        group_payload = [
            {
                "group_code": item.group_code,
                "enabled": item.enabled,
                "allowed_channels": item.allowed_channels,
            }
            for item in groups
            if item.group_code in group_codes
        ]

        routes = build_delivery_matrix(channels=channel_payload, groups=group_payload)

        release_entry = build_release_entry(
            snapshot_id=str(snapshot.id),
            actor=actor,
            release_state="released",
            channel_codes=channel_codes,
            group_codes=group_codes,
            note=note,
        )
        self.delivery_repo.create_release_log(ReportReleaseLog(**release_entry))

        now = datetime.now(timezone.utc)
        logs = [
            ReportDeliveryLog(
                snapshot_id=snapshot.id,
                channel_code=channel_code,
                group_code=group_code,
                delivery_state="queued",
                actor=actor,
                attempted_at=now,
                details={"route": {"channel": channel_code, "group": group_code}},
                note="Delivery queued after controlled release.",
            )
            for channel_code, group_code in routes
        ]

        if logs:
            self.delivery_repo.create_delivery_logs(logs)

        return self.get_delivery_plane(snapshot.id)

    def mark_delivery_outcome(
        self,
        *,
        delivery_log_id: uuid.UUID,
        outcome: str,
        actor: str | None,
        note: str | None,
    ) -> dict:
        row = (
            self.db.query(ReportDeliveryLog)
            .filter(ReportDeliveryLog.id == delivery_log_id)
            .first()
        )
        if row is None:
            return {}

        row.delivery_state = next_delivery_state(
            current_state=row.delivery_state,
            outcome=outcome,
        )
        if row.delivery_state == "delivered":
            row.delivered_at = datetime.now(timezone.utc)
        row.actor = actor
        row.note = note or row.note

        self.delivery_repo.save_delivery_log(row)
        return {
            "id": str(row.id),
            "delivery_state": row.delivery_state,
        }
