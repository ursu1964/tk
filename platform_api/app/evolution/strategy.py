from __future__ import annotations


class DecisionStrategy:
    def __init__(self, weights: dict | None = None) -> None:
        self.weights = weights or {
            "chaos": 0.4,
            "anomaly": 0.3,
            "pressure": 0.3,
        }

    def score(self, context: dict) -> float:
        return round(
            (self.weights.get("chaos", 0) * float(context.get("chaos_score", 0.0)))
            + (self.weights.get("anomaly", 0) * float(context.get("ml_anomaly_score", 0.0)))
            + (self.weights.get("pressure", 0) * min(1.0, float(context.get("pressure", 0.0)) / 100.0)),
            4,
        )

    def normalize(self) -> dict:
        total = sum(max(0.0, value) for value in self.weights.values()) or 1.0
        self.weights = {key: round(max(0.0, value) / total, 4) for key, value in self.weights.items()}
        return self.weights

    def update(self, outcome: dict) -> dict:
        if float(outcome.get("incident_reduction", 0.0)) > 0.2:
            self.weights["chaos"] = self.weights.get("chaos", 0.0) + 0.05
        if float(outcome.get("side_effects", 0.0)) > 0.1:
            self.weights["anomaly"] = self.weights.get("anomaly", 0.0) - 0.03
        if float(outcome.get("sla_improvement", 0.0)) > 0.1:
            self.weights["pressure"] = self.weights.get("pressure", 0.0) + 0.02
        return self.normalize()
