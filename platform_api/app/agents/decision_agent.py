from __future__ import annotations

from app.agents.core.base_agent import BaseAgent
from app.runtime.autonomy.decision_engine import decide


class DecisionAgent(BaseAgent):
    name = "decision_agent"

    def decide_actions(self, signals: dict, diagnosis: dict, forecast: dict) -> list[str]:
        context = {
            "environment": signals.get("environment", "local"),
            "zone": "CRITICAL" if signals.get("chaos", 0) > 0.8 else signals.get("zone", "STABLE"),
            "pressure": signals.get("pressure", 0),
            "chaos_score": signals.get("chaos", 0),
            "instability": max(float(signals.get("chaos", 0)), float(forecast.get("prediction", 0)) / 100.0),
            "ml_anomaly_score": float(signals.get("anomaly", 0)),
            "ml_forecast_peak": float(forecast.get("prediction", 0)),
            "signals": diagnosis.get("affected_services", []),
        }
        return decide(context)

    def process(self, event: dict) -> dict:
        payload = event.get("payload", {})
        return {"decisions": self.decide_actions(payload.get("signals", {}), payload.get("diagnosis", {}), payload.get("forecast", {}))}
