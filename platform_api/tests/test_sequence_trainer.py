from __future__ import annotations

from app.mlops.training.sequence_trainer import train_sequence_model


def test_sequence_trainer_builds_versioned_artifact():
    result = train_sequence_model(
        series=[2, 3, 4, 6, 8, 11, 15, 18, 22, 27],
        model_name="pressure_forecast",
        dataset_version="dataset-v1",
        feature_version="feature-v1",
        feature_definition="daily incident pressure over time",
    )

    assert result["version"].startswith("pressure_forecast-sequence-")
    assert result["metrics"]["training_mode"] == "sequence"
    assert result["metrics"]["mae"] >= 0
    assert result["backtest"]
    assert result["summary"][0].startswith("Sequence model")
