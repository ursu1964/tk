from __future__ import annotations


def orchestrate(context: dict) -> str:
    chaos = float(context.get("chaos", context.get("chaos_score", 0.0)) or 0.0)
    priority = int(context.get("priority", 3) or 3)
    if chaos > 0.8:
        return "swarm"
    if priority == 1:
        return "rl"
    return "rule"
