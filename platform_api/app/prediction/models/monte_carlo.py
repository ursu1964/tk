from __future__ import annotations

import hashlib
import random


def _seed_from_features(features: dict) -> int:
    raw = "|".join(f"{key}={features.get(key)}" for key in sorted(features))
    digest = hashlib.sha256(raw.encode("utf-8")).hexdigest()
    return int(digest[:16], 16)


def run_monte_carlo_model(features: dict, *, samples: int = 256) -> dict:
    rng = random.Random(_seed_from_features(features))
    chaos = float(features.get("chaos", 0.0) or 0.0)
    entropy = float(features.get("entropy", 0.0) or 0.0)
    event_density = float(features.get("event_density", 0.0) or 0.0)
    dependency_degree = float(features.get("dependency_degree", 0.0) or 0.0)

    outcomes: list[float] = []
    incident_counts: list[int] = []
    downtime_costs: list[float] = []
    for _ in range(samples):
        volatility = rng.uniform(0.82, 1.18) + chaos * 0.35 + entropy * 0.1
        propagation = rng.uniform(0.0, 1.0) * (event_density * 0.08 + dependency_degree * 0.03)
        failure_probability = min(0.99, max(0.01, chaos * 0.55 + entropy * 0.18 + propagation * 0.18))
        outcomes.append(failure_probability)
        incident_counts.append(max(0, int(round((event_density * 1.2) + (chaos * 12.0) + rng.uniform(-2.0, 2.0)))))
        downtime_costs.append(max(0.0, (chaos * 50000.0) + (entropy * 12000.0) + rng.uniform(-2500.0, 2500.0)))

    mean_failure = sum(outcomes) / len(outcomes)
    mean_incidents = sum(incident_counts) / len(incident_counts)
    variance = sum((value - mean_failure) ** 2 for value in outcomes) / max(1, len(outcomes))
    estimated_loss = sum(downtime_costs) / len(downtime_costs)

    return {
        "family": "monte_carlo",
        "version": "v1",
        "samples": samples,
        "failure_probability": round(mean_failure, 4),
        "avg_incident_count": round(mean_incidents, 2),
        "variance": round(variance, 6),
        "estimated_loss": round(estimated_loss, 2),
        "explanation": "Repeated stochastic trials sample uncertainty around chaos, entropy, and dependency pressure.",
    }
