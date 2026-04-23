from __future__ import annotations

import math
from collections import Counter
from typing import Any


class EntropyShannonModule:
    name = "entropy_shannon"
    version = "1.0.0"

    def execute(self, data: dict[str, Any], context: dict[str, Any]) -> dict[str, Any]:
        series = [float(item) for item in data.get("time_series", []) if item is not None]
        if not series:
            return {
                "entropy": 0.0,
                "samples": 0,
                "classification": "stable",
                "time_series": [],
                "incident_count": int(data.get("incident_count", data.get("event_count", 0)) or 0),
                "event_count": int(data.get("event_count", 0) or 0),
            }

        rounded = [round(item, 1) for item in series]
        counts = Counter(rounded)
        total = float(sum(counts.values()))
        probs = [count / total for count in counts.values() if count > 0]
        entropy = -sum(prob * math.log(prob + 1e-9) for prob in probs)
        classification = "chaotic" if entropy > 2.0 else "stable"

        return {
            "entropy": round(float(entropy), 6),
            "samples": len(series),
            "classification": classification,
            "time_series": series,
            "incident_count": int(data.get("incident_count", data.get("event_count", 0)) or 0),
            "event_count": int(data.get("event_count", 0) or 0),
        }
