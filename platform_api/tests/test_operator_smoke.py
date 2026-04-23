from __future__ import annotations

from app.ai import plan_pipeline
from app.ai.hybrid.pipeline import build_hybrid_reasoning
from app.ai.swarm.agents.failover_agent import FailoverAgent
from app.ai.swarm.agents.restart_agent import RestartAgent
from app.ai.swarm.agents.scale_agent import ScaleAgent
from app.gnn import TopologyGNN, build_graph_sample, predict_action, predict_root_cause
from app.domain.autonomy.lstm_forecast import build_lstm_forecast
from app.prediction.anomaly import build_prediction_anomaly_summary
from app.prediction.pipeline import run_prediction_pipeline
from app.services.module_registry_service import ModuleRegistryService
from app.mlops.training.sequence_trainer import train_sequence_model


def test_operator_smoke_flow_across_core_layers():
    module_service = ModuleRegistryService()
    catalog = module_service.catalog(scope="core")
    assert catalog["scope"] == "core"
    assert "advisory_rules_engine" in catalog["modules"]

    core_output = module_service.run_production_core(
        input_data={
            "events": [
                {"source": "server-1", "target": "server-2", "severity": 1},
                {"source": "server-2", "target": "server-3", "severity": 4},
                {"source": "server-3", "target": "server-4", "severity": 5},
            ]
        },
        context={"analysis_id": "analysis-smoke", "workspace_id": "workspace-smoke"},
    )
    assert core_output["output"]["advisory"]["action"] in {"monitor", "monitor_hotspots", "investigate_root_cause"}

    graph = build_graph_sample(
        nodes=[
            {"node_id": "server:db", "kind": "server", "features": {"pressure": 0.9, "chaos": 0.85}},
            {"node_id": "application:api", "kind": "application", "features": {"pressure": 0.5, "chaos": 0.2}},
            {"node_id": "application:web", "kind": "application", "features": {"pressure": 0.2, "chaos": 0.1}},
        ],
        edges=[
            {"source": "server:db", "target": "application:api", "weight": 0.9},
            {"source": "application:api", "target": "application:web", "weight": 0.4},
        ],
        anchor_incident_id="incident-smoke",
        scenario="cascade_failure",
    )
    root_cause = predict_root_cause(TopologyGNN(), graph)
    fusion = predict_action(graph)

    assert root_cause["root_node"] == "server:db"
    assert fusion["advisory_only"] is True

    prediction = run_prediction_pipeline(
        incident_detail={
            "sys_id": "incident-smoke",
            "priority": 1,
            "impact": 4,
            "urgency": 4,
            "business_duration": 36,
            "reopen_count": 2,
            "related_servers": ["server:db"],
            "related_applications": ["application:api"],
            "related_events": [1, 2, 3],
        },
        context={"priority": 1, "chaos_score": 0.8, "entropy": 0.6},
        topology={
            "system_chaos": 0.78,
            "entropy": 0.5,
            "base_chaos": {"server:db": 0.9, "application:api": 0.5},
            "effective_chaos": {"server:db": 0.88, "application:api": 0.56},
            "graph": {"server:db": ["application:api"], "application:api": ["application:web"]},
            "topology_intelligence": {"node_count": 2},
            },
            simulation={"metrics": {"propagation_count": 4, "chaos_score": 0.74, "entropy": 0.55}},
            steps=6,
        )
    forecast = build_lstm_forecast(series=[10, 12, 15, 17, 20], horizon=6)
    anomaly_summary = build_prediction_anomaly_summary(
        forecast=forecast,
        ranked_scenarios=[
            {"recommended_action": "restart_service"},
            {"recommended_action": "scale_cluster"},
            {"recommended_action": "failover"},
        ],
    )

    assert prediction["coverage"] == ["markov", "monte_carlo", "lstm", "chaos"]
    assert anomaly_summary["risk_level"] in {"low", "medium", "high", "critical"}
    assert anomaly_summary["signals"]

    sequence_training = train_sequence_model(
        series=[2, 3, 5, 8, 13, 21, 34, 55, 89, 144],
        model_name="pressure_forecast",
        dataset_version="dataset-smoke",
        feature_version="feature-smoke",
        feature_definition="smoke pressure series",
    )
    assert sequence_training["metrics"]["training_mode"] == "sequence"
    assert sequence_training["version"].startswith("pressure_forecast-sequence-")

    plan = plan_pipeline(
        {"chaos": 0.9, "priority": 5, "shadow_mode": True},
        agents=[RestartAgent(), ScaleAgent(), FailoverAgent()],
    )
    assert plan["status"] in {"shadow", "blocked"}
    assert "allowed" in plan

    hybrid = build_hybrid_reasoning(
        incident_detail={"sys_id": "incident-smoke", "number": "INC001"},
        context={"priority": 1, "scenario_description": "latency spike on api"},
        topology={
            "system_chaos": 0.78,
            "graph": {"server:db": ["application:api"], "application:api": ["application:web"]},
            "base_chaos": {"server:db": 0.9, "application:api": 0.5},
            "effective_chaos": {"server:db": 0.88, "application:api": 0.56},
        },
        forecast={"trend": "increasing", "peak": 78.4, "confidence": 0.71},
        anomaly_summary={"confidence": 0.67, "risk_band": "medium"},
        advisory={
            "recommended_action": "Investigate root cause",
            "risk": "medium",
            "priority_order": ["INC001", "INC001", "cascade_failure"],
        },
        shadow_ai_plan={"action": "restart_db", "advisory_only": True},
    )
    assert hybrid["status"] == "shadow"
    assert hybrid["recommendation"]["advisory_only"] is True
