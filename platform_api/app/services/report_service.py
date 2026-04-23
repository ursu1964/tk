from __future__ import annotations

from datetime import datetime, timezone

from fastapi.encoders import jsonable_encoder

from app.models.report_snapshot import ReportSnapshot
from app.repositories.analytics_repository import AnalyticsRepository
from app.repositories.report_snapshot_repository import ReportSnapshotRepository
from app.services.analytics_service import AnalyticsService


class ReportService:
    def __init__(
        self,
        analytics_repo: AnalyticsRepository,
        snapshot_repo: ReportSnapshotRepository | None = None,
    ) -> None:
        self.analytics_repo = analytics_repo
        self.analytics_service = AnalyticsService(analytics_repo)
        self.snapshot_repo = snapshot_repo

    def build_analytics_summary_report(self) -> dict:
        summary = self.analytics_service.get_summary()
        breaches = self.analytics_repo.get_sla_breaches(limit=50)
        trends = self.analytics_repo.incidents_over_time(bucket="day", limit=30)

        return {
            "report_name": "Analytics Summary Report",
            "generated_at": datetime.now(timezone.utc),
            "total_open_incidents": summary["total_open_incidents"],
            "total_sla_breaches": summary["total_sla_breaches"],
            "total_pressure": summary["total_pressure"],
            "top_hotspot_server": summary["top_hotspot_server"],
            "pressure_breakdown": summary["pressure_breakdown"],
            "hotspot_servers": summary["hotspot_servers"],
            "incidents_over_time": [
                {
                    "bucket_start": row.bucket_start,
                    "incident_count": row.incident_count,
                }
                for row in trends
            ],
            "sla_breaches": [
                {
                    "incident_id": str(row.sys_id),
                    "number": row.number,
                    "state": row.state,
                    "priority": row.priority,
                    "opened_at": row.opened_at,
                    "sla_due": row.sla_due,
                    "minutes_past_sla": int(row.minutes_past_sla or 0),
                }
                for row in breaches
            ],
        }

    def create_analytics_summary_snapshot(self, generated_by: str = "local_api") -> ReportSnapshot:
        if self.snapshot_repo is None:
            raise ValueError("snapshot_repo is required to persist report snapshots")

        payload = self.build_analytics_summary_report()
        summary_text = (
            f"Open={payload['total_open_incidents']}, "
            f"SLA breaches={payload['total_sla_breaches']}, "
            f"Pressure={payload['total_pressure']}, "
            f"Top hotspot={payload['top_hotspot_server'] or 'N/A'}"
        )

        snapshot = ReportSnapshot(
            report_name=payload["report_name"],
            report_type="analytics_summary",
            generated_at=payload["generated_at"],
            generated_by=generated_by,
            summary_text=summary_text,
            payload=jsonable_encoder(payload),
        )
        return self.snapshot_repo.create(snapshot)
