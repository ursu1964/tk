from __future__ import annotations

from dataclasses import dataclass

from app.mlops.evaluation.backtest_engine import backtest
from app.mlops.evaluation.metrics import evaluate_backtest
from app.mlops.lineage.versioning import now_version


@dataclass
class SequenceForecastModel:
    model_name: str
    version: str
    dataset_version: str
    feature_version: str
    alpha: float
    decay: float
    bias: float
    window: int = 8

    def predict(self, window_series: list[float]) -> float:
        values = [float(item) for item in window_series if item is not None]
        if not values:
            return 0.0

        hidden = values[0]
        velocity = 0.0
        for value in values[1:]:
            delta = value - hidden
            hidden = (self.alpha * value) + ((1 - self.alpha) * hidden)
            velocity = (self.decay * velocity) + ((1 - self.decay) * delta)

        next_value = hidden + (velocity * 0.6) + self.bias
        return round(max(0.0, next_value), 2)


def _grid_candidates() -> list[tuple[float, float, float]]:
    return [
        (0.35, 0.78, -0.15),
        (0.35, 0.84, 0.0),
        (0.35, 0.9, 0.1),
        (0.5, 0.78, -0.1),
        (0.5, 0.84, 0.0),
        (0.5, 0.9, 0.1),
        (0.65, 0.78, -0.05),
        (0.65, 0.84, 0.0),
        (0.65, 0.9, 0.05),
        (0.8, 0.84, 0.0),
        (0.8, 0.9, 0.05),
    ]


def _build_model(
    *,
    series: list[float],
    model_name: str,
    dataset_version: str,
    feature_version: str,
    window: int,
) -> SequenceForecastModel:
    cleaned = [float(item) for item in series if item is not None]
    evaluation_window = min(window, max(3, len(cleaned) // 2)) if cleaned else window

    best_model: SequenceForecastModel | None = None
    best_score: tuple[float, float, float] | None = None

    for alpha, decay, bias in _grid_candidates():
        candidate = SequenceForecastModel(
            model_name=model_name,
            version=now_version(f"{model_name}-sequence"),
            dataset_version=dataset_version,
            feature_version=feature_version,
            alpha=alpha,
            decay=decay,
            bias=bias,
            window=evaluation_window,
        )
        results = backtest(candidate, cleaned, window=evaluation_window) if cleaned else []
        metrics = evaluate_backtest(results, threshold=max(cleaned) * 0.75 if cleaned else 0.0)
        score = (
            float(metrics["mae"]),
            float(metrics["missed_spikes"]),
            -float(metrics["directional_accuracy"]),
        )
        if best_score is None or score < best_score:
            best_score = score
            best_model = candidate

    return best_model or SequenceForecastModel(
        model_name=model_name,
        version=now_version(f"{model_name}-sequence"),
        dataset_version=dataset_version,
        feature_version=feature_version,
        alpha=0.5,
        decay=0.84,
        bias=0.0,
        window=evaluation_window,
    )


def train_sequence_model(
    *,
    series: list[float],
    model_name: str,
    dataset_version: str,
    feature_version: str,
    feature_definition: str,
) -> dict:
    cleaned = [float(item) for item in series if item is not None]
    window = min(12, max(4, len(cleaned) // 2 or 4))
    model = _build_model(
        series=cleaned,
        model_name=model_name,
        dataset_version=dataset_version,
        feature_version=feature_version,
        window=window,
    )
    results = backtest(model, cleaned, window=min(window, max(3, len(cleaned) // 2))) if cleaned else []
    metrics = evaluate_backtest(results, threshold=max(cleaned) * 0.75 if cleaned else 0.0)
    metrics = {
        **metrics,
        "training_mode": "sequence",
        "alpha": model.alpha,
        "decay": model.decay,
        "bias": model.bias,
        "window": model.window,
        "predicted_pressure": model.predict(cleaned[-min(len(cleaned), model.window) :]) if cleaned else 0.0,
    }
    return {
        "model_name": model.model_name,
        "version": model.version,
        "dataset_version": model.dataset_version,
        "feature_version": model.feature_version,
        "feature_definition": feature_definition,
        "window": model.window,
        "parameters": {
            "alpha": model.alpha,
            "decay": model.decay,
            "bias": model.bias,
        },
        "backtest": results,
        "metrics": metrics,
        "summary": [
            f"Sequence model {model.version} trained with alpha {model.alpha} and decay {model.decay}.",
            f"Validation MAE {metrics['mae']} and missed spikes {metrics['missed_spikes']}.",
        ],
    }
