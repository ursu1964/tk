from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy.orm import Session


class MetricsWriter:
    def __init__(self, db: Session) -> None:
        self.db = db

    def write(self, name: str, value: float, dimension: dict | None = None, tenant_id: str | None = None) -> None:
        self.db.execute(
            """
            INSERT INTO metrics_timeseries
            (id, tenant_id, metric_name, value, dimension, timestamp, created_at)
            VALUES (:id, :tenant_id, :name, :value, :dimension, :timestamp, :created_at)
            """,
            {
                "id": uuid.uuid4(),
                "tenant_id": tenant_id or "default",
                "name": name,
                "value": float(value),
                "dimension": dimension or {},
                "timestamp": datetime.now(timezone.utc),
                "created_at": datetime.now(timezone.utc),
            },
        )
        self.db.commit()
