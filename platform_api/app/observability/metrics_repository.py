from __future__ import annotations

from sqlalchemy import text
from sqlalchemy.orm import Session


class MetricsRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_series(self, metric_name: str, limit: int = 50, tenant_id: str | None = None):
        tenant_clause = "AND tenant_id = :tenant_id" if tenant_id else ""
        return self.db.execute(
            text(
                """
                SELECT timestamp, value, dimension
                FROM metrics_timeseries
                WHERE metric_name = :name
                """ + tenant_clause + """
                ORDER BY timestamp DESC
                LIMIT :limit
                """
            ),
            {"name": metric_name, "limit": limit, **({"tenant_id": tenant_id} if tenant_id else {})},
        ).mappings().all()

    def list_metric_names(self, limit: int = 20, tenant_id: str | None = None) -> list[str]:
        tenant_clause = "WHERE tenant_id = :tenant_id" if tenant_id else ""
        rows = self.db.execute(
            text(
                """
                SELECT DISTINCT metric_name
                FROM metrics_timeseries
                """ + tenant_clause + """
                ORDER BY metric_name ASC
                LIMIT :limit
                """
            ),
            {"limit": limit, **({"tenant_id": tenant_id} if tenant_id else {})},
        ).mappings().all()
        return [str(row["metric_name"]) for row in rows]
