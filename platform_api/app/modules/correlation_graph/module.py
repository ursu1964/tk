from __future__ import annotations

from collections import defaultdict
from typing import Any


class CorrelationGraphModule:
    name = "correlation_graph"
    version = "1.0.0"

    def execute(self, data: dict[str, Any], context: dict[str, Any]) -> dict[str, Any]:
        events = data.get("events", [])
        nodes: dict[str, dict[str, Any]] = {}
        edges: list[dict[str, str]] = []
        time_series: list[float] = []
        counts = defaultdict(int)

        for item in events:
            target = str(item.get("target", "unknown"))
            severity = float(item.get("severity", 0.0))
            counts[target] += 1
            nodes.setdefault(target, {"target": target, "observations": 0, "severity_sum": 0.0})
            nodes[target]["observations"] += 1
            nodes[target]["severity_sum"] += severity
            time_series.append(severity)
            if item.get("source"):
                edges.append({"source": str(item["source"]), "target": target})

        for node in nodes.values():
            node["average_severity"] = round(node["severity_sum"] / max(1, node["observations"]), 4)

        return {
            "graph": {
                "nodes": list(nodes.values()),
                "edges": edges,
            },
            "incident_count": len(events),
            "time_series": time_series,
            "event_count": len(events),
            "correlation": {
                "target_counts": dict(counts),
            },
        }
