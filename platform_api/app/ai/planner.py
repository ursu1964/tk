from __future__ import annotations

from typing import Any


def plan(reasoning: dict[str, Any]) -> dict[str, Any]:
    return {
        "objective": "keep the system stable and replayable",
        "preferred_action": reasoning.get("recommended_action", "do_nothing"),
        "alternatives": list(reasoning.get("alternatives") or []),
        "confidence": float(reasoning.get("confidence", 0.0) or 0.0),
        "approval_required": bool(reasoning.get("approval_required", False)),
        "advisory_only": bool(reasoning.get("safety", {}).get("advisory_only", True)),
        "reason": reasoning.get("explanation", ""),
    }
