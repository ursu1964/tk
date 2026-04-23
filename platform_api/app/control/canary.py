from __future__ import annotations


def run_canary(action: str, context: dict, decision: dict | None = None) -> dict:
    targets = list(context.get("targets") or context.get("related_servers") or context.get("related_applications") or [])
    if not targets:
        targets = [str(context.get("incident_id") or "incident")]
    subset_size = max(1, round(len(targets) * 0.2))
    subset = targets[:subset_size]
    confidence = float((decision or {}).get("confidence", 0.0) or 0.0)
    chaos = float(context.get("chaos_score", 0.0) or 0.0)
    error_rate = round(min(0.2, (chaos * 0.05) + ((1.0 - confidence) * 0.04)), 4)
    approved = error_rate < 0.05
    return {
        "approved": approved,
        "error_rate": error_rate,
        "subset": subset,
        "action": action,
        "message": "canary approved" if approved else "canary rejected due to elevated error rate",
    }
