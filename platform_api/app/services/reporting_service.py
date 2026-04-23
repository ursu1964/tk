from __future__ import annotations

from math import ceil
from statistics import mean

from fastapi.encoders import jsonable_encoder
from sqlalchemy.orm import Session

from app.models.report_snapshot import ReportSnapshot
from app.domain.reporting.report_pack_builder import build_report_pack
from app.domain.reporting.time_window import resolve_time_window
from app.repositories.report_snapshot_repository import ReportSnapshotRepository
from app.repositories.report_repository import ReportRepository
from app.services.feedback_service import FeedbackService


class ReportingService:
    def __init__(self, db: Session, snapshot_repo: ReportSnapshotRepository | None = None) -> None:
        self.repo = ReportRepository(db)
        self.snapshot_repo = snapshot_repo
        self.db = db
        self.feedback = FeedbackService(db)

    def build_report(
        self,
        *,
        preset: str | None,
        start_at: str | None,
        end_at: str | None,
        print_mode: bool,
    ) -> dict:
        window_start, window_end, resolved_preset = resolve_time_window(preset, start_at, end_at)

        bucket = "hour" if (window_end - window_start).days <= 2 else "day"
        analytics = self._build_analytics(window_start, window_end, bucket=bucket)
        forecast = self._build_forecast(analytics)
        learning = self.feedback.build_summary()

        return build_report_pack(
            preset=resolved_preset,
            start_at=window_start.isoformat(),
            end_at=window_end.isoformat(),
            analytics=analytics,
            forecast=forecast,
            learning=learning,
            print_mode=print_mode,
        )

    def create_report_pack_snapshot(
        self,
        *,
        preset: str | None,
        start_at: str | None,
        end_at: str | None,
        generated_by: str = "local_api",
    ) -> ReportSnapshot:
        if self.snapshot_repo is None:
            raise ValueError("snapshot_repo is required to persist report pack snapshots")

        payload = self.build_report(preset=preset, start_at=start_at, end_at=end_at, print_mode=False)
        summary_text = (
            f"Quality={payload['executive_summary']['overall_risk']}, "
            f"Breaches={payload['forecast_summary']['predicted_breaches']}, "
            f"Top hotspot={payload['executive_summary']['top_hotspot_server'] or 'N/A'}"
        )

        snapshot = ReportSnapshot(
            report_name=payload["title"],
            report_type="report_pack",
            generated_at=payload["window"]["generated_at"],
            generated_by=generated_by,
            summary_text=summary_text,
            payload=jsonable_encoder(payload),
        )
        return self.snapshot_repo.create(snapshot)

    def _build_analytics(self, start_at, end_at, *, bucket: str) -> dict:
        priority_distribution = self.repo.get_priority_distribution(start_at, end_at)
        hotspot_servers = self.repo.get_hotspot_servers(start_at, end_at, limit=10)
        hotspot_applications = self.repo.get_hotspot_applications(start_at, end_at, limit=10)
        incidents_over_time = self.repo.get_incident_trends(start_at, end_at, bucket=bucket)
        breach_count = self.repo.get_breach_count(start_at, end_at)
        waves = self._detect_waves(incidents_over_time)

        total_pressure = (
            priority_distribution["p1"] * 5
            + priority_distribution["p2"] * 4
            + priority_distribution["p3"] * 3
            + priority_distribution["p4"] * 2
            + priority_distribution["p5"]
            + priority_distribution["unassigned"]
        )

        return {
            "priority_distribution": priority_distribution,
            "hotspot_servers": hotspot_servers,
            "hotspot_applications": hotspot_applications,
            "incident_waves": waves,
            "incidents_over_time": incidents_over_time,
            "breach_count": breach_count,
            "total_pressure": total_pressure,
            "top_hotspot_server": hotspot_servers[0]["hostname"] if hotspot_servers else None,
            "top_hotspot_application": hotspot_applications[0]["name"] if hotspot_applications else None,
        }

    def _detect_waves(self, incidents_over_time: list[dict]) -> list[dict]:
        if not incidents_over_time:
            return []

        counts = [int(row["incident_count"]) for row in incidents_over_time]
        baseline = mean(counts)
        threshold = max(2.0, baseline * 1.35)

        waves: list[dict] = []
        for row in incidents_over_time:
            count = int(row["incident_count"])
            if count >= threshold:
                wave_score = round(count / baseline, 2) if baseline else float(count)
                waves.append(
                    {
                        "bucket_start": row["bucket_start"].isoformat()
                        if hasattr(row["bucket_start"], "isoformat")
                        else str(row["bucket_start"]),
                        "incident_count": count,
                        "is_wave": True,
                        "wave_score": wave_score,
                    }
                )

        return waves

    def _build_forecast(self, analytics: dict) -> dict:
        priority_distribution = analytics["priority_distribution"]
        trends = analytics["incidents_over_time"]
        breach_count = int(analytics.get("breach_count", 0))

        counts = [int(row["incident_count"]) for row in trends]
        recent_average = mean(counts[-3:]) if counts else 0.0
        baseline_average = mean(counts[:-3]) if len(counts) > 3 else recent_average
        trend_ratio = (recent_average / baseline_average) if baseline_average else 1.0

        pressure_weight = (
            priority_distribution["p1"] * 5
            + priority_distribution["p2"] * 4
            + priority_distribution["p3"] * 3
            + priority_distribution["p4"] * 2
            + priority_distribution["p5"]
            + priority_distribution["unassigned"]
        )
        pressure_ratio = min(1.0, pressure_weight / max(priority_distribution["total"] * 5, 1))
        wave_ratio = min(1.0, len(analytics["incident_waves"]) / max(len(trends), 1))

        growth_score = min(1.0, max(0.0, (trend_ratio - 1.0) * 0.45 + pressure_ratio * 0.35 + wave_ratio * 0.20))
        if growth_score >= 0.75:
            growth_level = "critical"
        elif growth_score >= 0.5:
            growth_level = "high"
        elif growth_score >= 0.25:
            growth_level = "medium"
        else:
            growth_level = "low"

        predicted_total_incidents = round(
            priority_distribution["total"] * (1.0 + max(trend_ratio - 1.0, 0.0) * 0.35 + wave_ratio * 0.10),
            1,
        )
        predicted_breaches = round(max(0, breach_count) * (1.0 + pressure_ratio + wave_ratio), 1)
        recommended_staff = max(
            1,
            ceil(
                (priority_distribution["p1"] * 5
                + priority_distribution["p2"] * 4
                + priority_distribution["p3"] * 3
                + priority_distribution["p4"] * 2
                + priority_distribution["p5"]
                + priority_distribution["unassigned"]) / 25
                + max(0, len(analytics["incident_waves"]) // 3)
            ),
        )

        return {
            "growth_risk": {
                "level": growth_level,
                "score": round(growth_score, 4),
            },
            "breach_forecast": {
                "predicted_breaches": predicted_breaches,
            },
            "staffing": {
                "predicted_total_incidents": predicted_total_incidents,
                "recommended_staff": recommended_staff,
            },
        }
