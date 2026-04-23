from __future__ import annotations

from typing import Any

from sqlalchemy.orm import Session

from app.core.config import settings
from app.integrations.mcp.base_client import BaseMcpClient


def _summary_line(*, source: str, available: bool, alerts_firing: int, anomalies: float, pressure: float) -> str:
    if not available:
        return "Live observability is unavailable, so the system is using local metrics only."
    if alerts_firing > 0 or anomalies >= 0.5 or pressure >= 50:
        return (
            f"Live observability from {source} shows active pressure, so the agents should treat this as a real operating signal."
        )
    return f"Live observability from {source} looks calm, so current recommendations can stay more measured."


class ObservabilityClient:
    def __init__(self, db: Session | None = None, base_client: BaseMcpClient | None = None) -> None:
        self.db = db
        self.base_client = base_client or BaseMcpClient(settings.MCP_OBSERVABILITY_URL, settings.MCP_TIMEOUT_SECONDS)

    def _remote_context(self) -> dict[str, Any] | None:
        return self.base_client.get_json("/observability/context")

    def build_context(self, *, local_metrics: dict[str, Any], anomaly: float, volatility: float, instability: float, chaos: float, latest_pressure: float) -> dict[str, Any]:
        remote = self._remote_context()
        if remote:
            remote.setdefault("source", "remote")
            return remote

        alerts = {
            "available": bool(local_metrics.get("available")),
            "active": int((local_metrics.get("active_alerts") or {}).get("active", 0) if isinstance(local_metrics.get("active_alerts"), dict) else local_metrics.get("active_alerts", 0) or 0),
            "firing": int((local_metrics.get("active_alerts") or {}).get("firing", 0) if isinstance(local_metrics.get("active_alerts"), dict) else local_metrics.get("firing_alerts", 0) or 0),
            "source": str(local_metrics.get("source") or "local"),
        }
        summary = _summary_line(
            source=str(local_metrics.get("source") or "local"),
            available=bool(local_metrics.get("available")),
            alerts_firing=alerts["firing"],
            anomalies=anomaly,
            pressure=latest_pressure,
        )
        business_effect = (
            "When observability is active, the agents can detect real pressure earlier, "
            "which usually means faster triage and fewer blind spots."
        )

        return {
            "source": "local",
            "source_system": str(local_metrics.get("source") or "local"),
            "available": bool(local_metrics.get("available")),
            "alerts": alerts,
            "summary": summary,
            "business_effect": business_effect,
            "signals": {
                "anomaly": round(float(anomaly), 4),
                "volatility": round(float(volatility), 4),
                "instability": round(float(instability), 4),
                "chaos": round(float(chaos), 4),
                "latest_pressure": round(float(latest_pressure), 4),
            },
            "live_metrics": {
                "cpu": float(local_metrics.get("cpu", 0.0) or 0.0),
                "memory": float(local_metrics.get("memory", 0.0) or 0.0),
                "latency_p95": float(local_metrics.get("latency_p95", 0.0) or 0.0),
                "error_rate": float(local_metrics.get("error_rate", 0.0) or 0.0),
                "request_rate": float(local_metrics.get("request_rate", 0.0) or 0.0),
                "available": bool(local_metrics.get("available")),
                "source": str(local_metrics.get("source") or "local"),
            },
        }
