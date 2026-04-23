from __future__ import annotations

from sqlalchemy.orm import Session

from app.models.incident import Incident
from app.integrations.mcp import ObservabilityClient
from app.observability.anomaly_detector import compute_anomaly
from app.observability.chaos_signals import chaos_score, reopen_instability, volatility
from app.observability.metrics_repository import MetricsRepository
from app.services.topology_intelligence_service import TopologyIntelligenceService
from app.services.topology_service import TopologyService
from app.services.prometheus_service import PrometheusService


class ObservabilityService:
    def __init__(self, db: Session, tenant_id: str | None = None) -> None:
        self.db = db
        self.repo = MetricsRepository(db)
        self.prometheus = PrometheusService()
        self.topology = TopologyService(db)
        self.topology_intelligence = TopologyIntelligenceService(db)
        self.observability = ObservabilityClient(db)
        self.tenant_id = tenant_id

    def get_status(self) -> dict:
        pressure_series = self.repo.get_series("incident.pressure", limit=30, tenant_id=self.tenant_id)
        breach_series = self.repo.get_series("incident.sla_breaches", limit=30, tenant_id=self.tenant_id)
        live_metrics = self.prometheus.live_metrics()
        active_alerts = self.prometheus.active_alerts()
        live_metrics_with_alerts = dict(live_metrics)
        live_metrics_with_alerts["active_alerts"] = active_alerts
        anomaly = compute_anomaly(pressure_series)
        pressure_volatility = volatility(pressure_series)
        incidents = (
            self.db.query(Incident).filter(Incident.tenant_id == self.tenant_id).all()
            if self.tenant_id
            else self.db.query(Incident).all()
        )
        instability = reopen_instability(incidents)
        chaos = chaos_score(
            instability=instability,
            volatility_value=pressure_volatility,
            anomaly=anomaly,
        )
        topology = self.topology.build_status()
        topology_intelligence = self.topology_intelligence.learn()
        effective_chaos = max(chaos, float(topology.get("system_chaos", 0.0)))
        live_chaos = chaos_score(
            instability=instability,
            volatility_value=float(live_metrics.get("latency_p95", 0.0)),
            anomaly=float(live_metrics.get("error_rate", 0.0)),
        )
        live_chaos = max(live_chaos, float(topology.get("system_chaos", 0.0)))
        observability_context = self.observability.build_context(
            local_metrics=live_metrics_with_alerts,
            anomaly=anomaly,
            volatility=pressure_volatility,
            instability=instability,
            chaos=effective_chaos,
            latest_pressure=float(pressure_series[0]["value"]) if pressure_series else 0.0,
        )

        return {
            "anomaly": anomaly,
            "volatility": pressure_volatility,
            "instability": instability,
            "local_chaos": chaos,
            "chaos": effective_chaos,
            "live_metrics": live_metrics,
            "active_alerts": active_alerts,
            "live_chaos": live_chaos,
            "prometheus_ok": bool(live_metrics.get("available")),
            "observability_context": observability_context,
            "topology": topology,
            "topology_intelligence": topology_intelligence,
            "pressure_series": [
                {
                    "timestamp": row["timestamp"].isoformat() if row.get("timestamp") else None,
                    "value": float(row["value"]),
                    "dimension": row.get("dimension") or {},
                }
                for row in pressure_series
            ],
            "breach_series": [
                {
                    "timestamp": row["timestamp"].isoformat() if row.get("timestamp") else None,
                    "value": float(row["value"]),
                    "dimension": row.get("dimension") or {},
                }
                for row in breach_series
            ],
            "latest_pressure": float(pressure_series[0]["value"]) if pressure_series else 0.0,
            "metrics_available": self.repo.list_metric_names(tenant_id=self.tenant_id),
        }
