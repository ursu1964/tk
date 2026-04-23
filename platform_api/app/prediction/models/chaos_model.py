from __future__ import annotations


def run_chaos_model(features: dict) -> dict:
    chaos = float(features.get("chaos", 0.0) or 0.0)
    entropy = float(features.get("entropy", 0.0) or 0.0)
    dependency_degree = float(features.get("dependency_degree", 0.0) or 0.0)
    event_density = float(features.get("event_density", 0.0) or 0.0)

    lyapunov = (chaos * 0.9) + (entropy * 0.25) + (dependency_degree * 0.04) + (event_density * 0.03) - 0.42
    if lyapunov > 0.55:
        classification = "highly unstable"
    elif lyapunov > 0.15:
        classification = "chaotic"
    elif lyapunov > -0.1:
        classification = "degrading"
    else:
        classification = "stable"

    return {
        "family": "chaos",
        "version": "v1",
        "chaos_score": round(min(1.0, max(0.0, chaos)), 4),
        "lyapunov_exponent": round(lyapunov, 4),
        "classification": classification,
        "stability_band": "diverging" if lyapunov > 0.15 else "converging",
        "explanation": "Chaos score and Lyapunov-style drift estimate stability and divergence.",
    }
