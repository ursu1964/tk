from __future__ import annotations

from app.ai.rl.dataset import STATE_FEATURE_ORDER, build_real_training_dataset
from app.ai.rl.training_service import train_from_real_dataset


def test_rl_dataset_and_training_from_measured_signals() -> None:
    dataset = build_real_training_dataset(
        records=[
            {
                "action": "restart_service",
                "context": {"priority": 1, "chaos_score": 0.82, "pressure": 91, "tenant_id": "default"},
                "outcome": {"success": True, "stability_gain": 0.8, "downtime": 1.0, "cost": 2.0},
                "observability": [
                    {"metric_name": "cognitive.pipeline_latency_seconds", "value": 0.21},
                    {"metric_name": "cognitive.decision_confidence", "value": 0.74},
                    {"metric_name": "cognitive.execution_success", "value": 1.0},
                    {"metric_name": "cognitive.pressure", "value": 91.0},
                ],
                "created_at": "2026-04-22T01:00:00+00:00",
            },
            {
                "action": "scale_cluster",
                "context": {"priority": 2, "chaos_score": 0.55, "pressure": 67, "tenant_id": "default"},
                "outcome": {"success": False, "stability_gain": 0.2, "downtime": 4.0, "cost": 3.0},
                "observability": [
                    {"metric_name": "cognitive.pipeline_latency_seconds", "value": 0.19},
                    {"metric_name": "cognitive.decision_confidence", "value": 0.52},
                    {"metric_name": "cognitive.execution_success", "value": 0.0},
                    {"metric_name": "cognitive.pressure", "value": 67.0},
                ],
                "created_at": "2026-04-22T01:10:00+00:00",
            },
        ]
    )

    assert len(dataset) == 2
    assert dataset[0]["reward"] != dataset[1]["reward"]
    assert dataset[0]["state_features"] == STATE_FEATURE_ORDER
    assert len(dataset[0]["state_vector"]) == len(STATE_FEATURE_ORDER)
    assert dataset[0]["state_vector"][dataset[0]["state_features"].index("execution_success")] == 1.0
    assert dataset[1]["state_vector"][dataset[1]["state_features"].index("execution_success")] == 0.0

    trained = train_from_real_dataset(db=None, dataset=dataset, epochs=2)
    assert trained["status"] == "completed"
    assert trained["dataset_size"] == 2
    assert trained["history"]
    assert trained["model"]["metrics"]["dataset_size"] == 2
