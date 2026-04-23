from __future__ import annotations

import math
from collections import Counter
from typing import Any

from app.modules.base import BaseModule


class ChaosEntropyModule:
    name = "chaos_entropy"
    version = "1.0.0"

    def execute(self, data: dict[str, Any], context: dict[str, Any]) -> dict[str, Any]:
        series = data.get("time_series", [])
        if not series:
            return {
                "entropy": 0.0,
                "classification": "stable",
                "samples": 0,
                "incident_count": int(data.get("incident_count", data.get("event_count", 0)) or 0),
                "event_count": int(data.get("event_count", 0) or 0),
            }

        values = [float(item) for item in series if item is not None]
        if not values:
            return {"entropy": 0.0, "classification": "stable", "samples": 0}

        rounded = [round(item, 1) for item in values]
        counts = Counter(rounded)
        total = float(sum(counts.values()))
        probs = [count / total for count in counts.values() if count > 0]
        entropy = -sum(prob * math.log(prob + 1e-9) for prob in probs)
        classification = "chaotic" if entropy > 1.5 else "stable"

        return {
            "entropy": round(float(entropy), 6),
            "classification": classification,
            "samples": len(values),
            "window": len(series),
            "incident_count": int(data.get("incident_count", data.get("event_count", 0)) or 0),
            "event_count": int(data.get("event_count", 0) or 0),
        }
