from __future__ import annotations

from app.repositories.analytics_repository import AnalyticsRepository


class AnalyticsService:
    PRIORITY_WEIGHTS = {
        1: 5,
        2: 4,
        3: 3,
        4: 2,
        5: 1,
        None: 1,
    }

    def __init__(self, repo: AnalyticsRepository, tenant_id: str | None = None) -> None:
        self.repo = repo
        self.tenant_id = tenant_id

    def get_incident_pressure_summary(self) -> dict:
        rows = self.repo.active_incident_counts_by_priority(tenant_id=self.tenant_id)
        breakdown = []
        total_pressure = 0

        for row in rows:
            weight = self.PRIORITY_WEIGHTS.get(row.priority, 1)
            weighted_pressure = row.active_incident_count * weight
            total_pressure += weighted_pressure
            breakdown.append(
                {
                    "priority": row.priority,
                    "active_incident_count": row.active_incident_count,
                    "weight": weight,
                    "weighted_pressure": weighted_pressure,
                }
            )

        return {
            "total_pressure": total_pressure,
            "breakdown": breakdown,
        }

    def get_hotspot_servers(self, limit: int = 10) -> list[dict]:
        rows = self.repo.server_incident_priority_breakdown(tenant_id=self.tenant_id)
        aggregate: dict[str, dict] = {}

        for row in rows:
            server_id = str(row.server_id)
            if server_id not in aggregate:
                aggregate[server_id] = {
                    "server_id": server_id,
                    "hostname": row.hostname,
                    "incident_count": 0,
                    "weighted_score": 0,
                }

            weight = self.PRIORITY_WEIGHTS.get(row.priority, 1)
            aggregate[server_id]["incident_count"] += row.incident_count
            aggregate[server_id]["weighted_score"] += row.incident_count * weight

        return sorted(
            aggregate.values(),
            key=lambda item: (
                -item["weighted_score"],
                -item["incident_count"],
                item["hostname"],
            ),
        )[:limit]

    def get_summary(self) -> dict:
        pressure = self.get_incident_pressure_summary()
        hotspots = self.get_hotspot_servers(limit=5)
        trends = self.repo.incidents_over_time(bucket="day", limit=7, tenant_id=self.tenant_id)

        return {
            "total_open_incidents": self.repo.total_open_incidents(tenant_id=self.tenant_id),
            "total_sla_breaches": self.repo.total_sla_breach_count(tenant_id=self.tenant_id),
            "total_pressure": pressure["total_pressure"],
            "top_hotspot_server": hotspots[0]["hostname"] if hotspots else None,
            "incidents_last_7_buckets": [
                {
                    "bucket_start": row.bucket_start,
                    "incident_count": row.incident_count,
                }
                for row in trends
            ],
            "pressure_breakdown": pressure["breakdown"],
            "hotspot_servers": hotspots,
        }
