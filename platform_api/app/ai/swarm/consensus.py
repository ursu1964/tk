from __future__ import annotations

from collections import defaultdict


def consensus(proposals: list[dict]) -> dict:
    if not proposals:
        return {"action": "do_nothing", "confidence": 0.0, "votes": {}, "advisory_only": True}

    scored: dict[str, float] = defaultdict(float)
    votes: dict[str, int] = defaultdict(int)
    for proposal in proposals:
        action = str(proposal.get("action", "do_nothing"))
        score = float(proposal.get("confidence", 0.0) or 0.0)
        scored[action] += score
        votes[action] += 1

    winning_action = max(scored, key=scored.get)
    total = sum(scored.values()) or 1.0
    confidence = round(scored[winning_action] / total, 4)
    advisory_only = len(scored) > 1 and confidence < 0.55
    return {
        "action": winning_action,
        "confidence": confidence,
        "votes": dict(votes),
        "advisory_only": advisory_only,
    }
