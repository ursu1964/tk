from __future__ import annotations

from typing import Any


class AdvisoryRulesEngineModule:
    name = "advisory_rules_engine"
    version = "1.0.0"

    def execute(self, data: dict[str, Any], context: dict[str, Any]) -> dict[str, Any]:
        entropy = float(data.get("entropy", 0.0) or 0.0)
        incidents = int(data.get("incident_count", data.get("event_count", 0)) or 0)
        stability_state = str(data.get("stability_state", "stable"))

        if entropy >= 2.0 and incidents > 5:
            action = "investigate_root_cause"
            priority = "P1"
            rationale = "high_entropy_high_incident_count"
        elif stability_state == "unstable":
            action = "monitor_hotspots"
            priority = "P2"
            rationale = "unstable_stability_state"
        else:
            action = "monitor"
            priority = "P3"
            rationale = "operationally_stable"

        return {
            "advisory": {
                "action": action,
                "priority": priority,
                "rationale": rationale,
            },
            "entropy": entropy,
            "incident_count": incidents,
            "stability_state": stability_state,
        }
