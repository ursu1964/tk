from __future__ import annotations

from app.prediction.evaluation import evaluate_prediction_metrics
from app.prediction.features import build_feature_vector
from app.prediction.models import (
    run_chaos_model,
    run_lstm_model,
    run_markov_model,
    run_monte_carlo_model,
)


def run_prediction_pipeline(*, incident_detail: dict, context: dict, topology: dict, simulation: dict, steps: int) -> dict:
    feature_vector = build_feature_vector(
        incident_detail=incident_detail,
        context=context,
        topology=topology,
        simulation=simulation,
    )
    markov = run_markov_model(feature_vector)
    monte_carlo = run_monte_carlo_model(feature_vector, samples=max(64, steps * 32))
    lstm = run_lstm_model(feature_vector, steps=steps)
    chaos = run_chaos_model(feature_vector)
    evaluation = evaluate_prediction_metrics(markov=markov, monte_carlo=monte_carlo, lstm=lstm, chaos=chaos)
    return {
        "feature_vector": feature_vector,
        "markov": markov,
        "monte_carlo": monte_carlo,
        "lstm": lstm,
        "chaos": chaos,
        "evaluation": evaluation,
        "coverage": ["markov", "monte_carlo", "lstm", "chaos"],
    }
