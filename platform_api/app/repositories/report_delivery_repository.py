from __future__ import annotations

from sqlalchemy.orm import Session

from app.models.report_channel import ReportChannel
from app.models.report_recipient_group import ReportRecipientGroup
from app.models.report_delivery_log import ReportDeliveryLog
from app.models.report_release_log import ReportReleaseLog


class ReportDeliveryRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_channels(self) -> list[ReportChannel]:
        return (
            self.db.query(ReportChannel)
            .order_by(ReportChannel.display_name.asc())
            .all()
        )

    def list_groups(self) -> list[ReportRecipientGroup]:
        return (
            self.db.query(ReportRecipientGroup)
            .order_by(ReportRecipientGroup.display_name.asc())
            .all()
        )

    def create_delivery_logs(self, rows: list[ReportDeliveryLog]) -> None:
        self.db.add_all(rows)
        self.db.commit()

    def list_delivery_logs(self, snapshot_id) -> list[ReportDeliveryLog]:
        return (
            self.db.query(ReportDeliveryLog)
            .filter(ReportDeliveryLog.snapshot_id == snapshot_id)
            .order_by(ReportDeliveryLog.attempted_at.desc())
            .all()
        )

    def create_release_log(self, row: ReportReleaseLog) -> ReportReleaseLog:
        self.db.add(row)
        self.db.commit()
        self.db.refresh(row)
        return row

    def list_release_logs(self, snapshot_id) -> list[ReportReleaseLog]:
        return (
            self.db.query(ReportReleaseLog)
            .filter(ReportReleaseLog.snapshot_id == snapshot_id)
            .order_by(ReportReleaseLog.released_at.desc())
            .all()
        )

    def save_delivery_log(self, row: ReportDeliveryLog) -> ReportDeliveryLog:
        self.db.add(row)
        self.db.commit()
        self.db.refresh(row)
        return row
