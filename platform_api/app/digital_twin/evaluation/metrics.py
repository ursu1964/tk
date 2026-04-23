from __future__ import annotations


class Metrics:
    def compute(self, history: list[dict]) -> dict:
        if not history:
            return {"avg_entropy": 0.0, "max_incidents": 0}

        return {
            "avg_entropy": sum(float(item.get("entropy", 0.0)) for item in history) / len(history),
            "max_incidents": max(int(item.get("incident_count", 0)) for item in history),
        }
