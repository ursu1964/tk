from __future__ import annotations

from collections import Counter
from typing import Any


def detect_swarm_anomalies(decisions: list[Any]) -> dict:
    normalized = [str(item).strip() for item in decisions if str(item).strip()]
    if not normalized:
        return {
            "conflict_score": 1.0,
            "anomaly_score": 1.0,
            "advisory_only": True,
            "consensus": None,
            "majority_action": None,
        }

    counts = Counter(normalized)
    majority_action, majority_count = counts.most_common(1)[0]
    conflict_score = 1.0 - (majority_count / len(normalized))
    anomaly_score = min(1.0, max(0.0, conflict_score + (0.2 if len(counts) > 2 else 0.0)))
    advisory_only = conflict_score >= 0.5 or anomaly_score >= 0.75
    consensus = majority_action if not advisory_only else None
    return {
        "conflict_score": round(conflict_score, 4),
        "anomaly_score": round(anomaly_score, 4),
        "advisory_only": advisory_only,
        "consensus": consensus,
        "majority_action": majority_action,
    }
