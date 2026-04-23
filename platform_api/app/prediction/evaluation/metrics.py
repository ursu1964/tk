from __future__ import annotations


def evaluate_prediction_metrics(*, markov: dict, monte_carlo: dict, lstm: dict, chaos: dict) -> dict:
    consensus = 1.0
    signals = [
        float(markov.get("failure_probability_next_24h", 0.0) or 0.0),
        float(monte_carlo.get("failure_probability", 0.0) or 0.0),
        float(lstm.get("confidence", 0.0) or 0.0),
        float(chaos.get("chaos_score", 0.0) or 0.0),
    ]
    consensus = round(sum(signals) / len(signals), 4)
    risk_score = round(
        min(
            1.0,
            max(
                0.0,
                (markov.get("failure_probability_next_24h", 0.0) or 0.0) * 0.35
                + (monte_carlo.get("failure_probability", 0.0) or 0.0) * 0.35
                + (chaos.get("chaos_score", 0.0) or 0.0) * 0.2
                + (1.0 - (lstm.get("confidence", 0.0) or 0.0)) * 0.1,
            ),
        ),
        4,
    )
    return {
        "consensus": consensus,
        "risk_score": risk_score,
        "family_count": 4,
        "coverage": {
            "markov": True,
            "monte_carlo": True,
            "lstm": True,
            "chaos": True,
        },
    }
