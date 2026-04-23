from __future__ import annotations


def run_markov_model(features: dict) -> dict:
    chaos = float(features.get("chaos", 0.0) or 0.0)
    entropy = float(features.get("entropy", 0.0) or 0.0)
    dependency_degree = float(features.get("dependency_degree", 0.0) or 0.0)
    event_density = float(features.get("event_density", 0.0) or 0.0)
    reopen_rate = float(features.get("reopen_rate", 0.0) or 0.0)

    state_score = min(1.0, max(0.0, (chaos * 0.45) + (entropy * 0.18) + (dependency_degree * 0.04) + (event_density * 0.03) + (reopen_rate * 0.2)))
    transition_matrix = [
        [0.78, 0.14, 0.06, 0.02, 0.0],
        [0.1, 0.58, 0.22, 0.08, 0.02],
        [0.04, 0.16, 0.48, 0.22, 0.1],
        [0.01, 0.08, 0.18, 0.45, 0.28],
        [0.18, 0.18, 0.18, 0.18, 0.28],
    ]
    if state_score >= 0.85:
        distribution = [0.02, 0.06, 0.18, 0.56, 0.18]
        likely_state = "failure"
    elif state_score >= 0.65:
        distribution = [0.05, 0.14, 0.34, 0.34, 0.13]
        likely_state = "critical"
    elif state_score >= 0.45:
        distribution = [0.1, 0.28, 0.38, 0.16, 0.08]
        likely_state = "warning"
    else:
        distribution = [0.42, 0.28, 0.16, 0.08, 0.06]
        likely_state = "stable"

    failure_probability = round(min(0.98, max(0.01, distribution[3] + distribution[4] * 0.7 + state_score * 0.15)), 4)
    return {
        "family": "markov",
        "version": "v1",
        "likely_state": likely_state,
        "state_score": round(state_score, 4),
        "failure_probability_next_24h": failure_probability,
        "state_distribution": {
            "stable": distribution[0],
            "warning": distribution[1],
            "critical": distribution[2],
            "failure": distribution[3],
            "recovery": distribution[4],
        },
        "transition_matrix": transition_matrix,
        "explanation": "State transitions are derived from current chaos, entropy, dependency pressure, and reopen activity.",
    }
