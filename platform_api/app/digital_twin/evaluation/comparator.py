from __future__ import annotations


class TwinComparator:
    def compare(self, results_a: dict, results_b: dict) -> dict:
        return {
            "entropy_diff": float(results_a.get("entropy", 0.0)) - float(results_b.get("entropy", 0.0)),
            "incident_diff": int(results_a.get("incident_count", 0)) - int(results_b.get("incident_count", 0)),
        }
