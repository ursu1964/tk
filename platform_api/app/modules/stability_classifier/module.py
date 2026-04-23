from __future__ import annotations

from typing import Any


class StabilityClassifierModule:
    name = "stability_classifier"
    version = "1.0.0"

    def execute(self, data: dict[str, Any], context: dict[str, Any]) -> dict[str, Any]:
        entropy = float(data.get("entropy", 0.0) or 0.0)
        lyapunov = data.get("lyapunov_exponent")
        incidents = int(data.get("incident_count", data.get("event_count", 0)) or 0)

        if entropy > 2.0 or (lyapunov is not None and float(lyapunov) > 0 and entropy > 1.8):
            state = "critical_chaos"
        elif entropy > 1.2 or incidents > 5:
            state = "unstable"
        else:
            state = "stable"

        result = {
            "stability_state": state,
            "entropy": entropy,
            "incident_count": incidents,
            "event_count": int(data.get("event_count", 0) or 0),
        }
        if lyapunov is not None:
            result["lyapunov_exponent"] = float(lyapunov)
        return result
