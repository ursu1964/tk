from __future__ import annotations

from app.repositories.analytics_repository import AnalyticsRepository
from app.services.analytics_service import AnalyticsService
from app.observability.metrics_writer import MetricsWriter
from app.runtime.runbooks.analytics_runbook import analytics_runbook
from app.runtime.workers.base_worker import BaseWorker


class AnalyticsWorker(BaseWorker):
    def process(self, job, db):
        repo = AnalyticsRepository(db)
        service = AnalyticsService(repo)
        result = service.get_summary()
        writer = MetricsWriter(db)
        writer.write("incident.pressure", float(result["total_pressure"]), {"source": "analytics_worker"})
        writer.write("incident.sla_breaches", float(result["total_sla_breaches"]), {"source": "analytics_worker"})
        writer.write("incident.hotspots", float(len(result.get("hotspot_servers", []))), {"source": "analytics_worker"})
        analytics_runbook(job, result)
