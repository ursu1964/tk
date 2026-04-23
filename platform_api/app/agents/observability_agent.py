from __future__ import annotations

from app.agents.core.base_agent import BaseAgent


def _compute_pressure(metrics: dict) -> float:
    return float(metrics.get("pressure", metrics.get("total_pressure", 0)) or 0)


def _detect_anomaly(metrics: dict) -> float:
    return min(1.0, round(float(metrics.get("chaos_score", 0.0) or 0.0), 2))


def _compute_chaos(metrics: dict) -> float:
    return min(1.0, round((_compute_pressure(metrics) / 100.0) + (_detect_anomaly(metrics) * 0.3), 2))


class ObservabilityAgent(BaseAgent):
    name = "observability_agent"

    def analyze(self, metrics: dict) -> dict:
        return {
            "pressure": _compute_pressure(metrics),
            "anomaly": _detect_anomaly(metrics),
            "chaos": _compute_chaos(metrics),
        }

    def process(self, event: dict) -> dict:
        return self.analyze(event.get("payload", {}))
