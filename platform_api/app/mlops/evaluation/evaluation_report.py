from __future__ import annotations


def build_evaluation_report(*, model_name: str, model_version: str, metrics: dict, backtest_results: list[dict]) -> dict:
    return {
        "model_name": model_name,
        "model_version": model_version,
        "metrics": metrics,
        "sample_count": len(backtest_results),
        "summary": [
            f"MAE {metrics.get('mae', 0)}",
            f"Missed spikes {metrics.get('missed_spikes', 0)}",
            f"Directional accuracy {metrics.get('directional_accuracy', 0)}",
        ],
    }
