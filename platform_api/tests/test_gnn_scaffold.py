from __future__ import annotations

from app.gnn import TopologyGNN, build_graph_sample, predict_action, predict_root_cause, train


def test_gnn_predict_root_cause():
    sample = build_graph_sample(
        nodes=[
            {"node_id": "server:db", "kind": "server", "features": {"pressure": 0.9, "chaos": 0.8}},
            {"node_id": "application:api", "kind": "application", "features": {"pressure": 0.4, "chaos": 0.2}},
            {"node_id": "application:web", "kind": "application", "features": {"pressure": 0.1, "chaos": 0.1}},
        ],
        edges=[
            {"source": "server:db", "target": "application:api", "weight": 0.9},
            {"source": "application:api", "target": "application:web", "weight": 0.4},
        ],
    )
    result = predict_root_cause(TopologyGNN(), sample)

    assert result["root_node"] == "server:db"
    assert result["influence_score"] > 0
    assert result["propagation_path"][0] == "server:db"


def test_gnn_train_returns_snapshot():
    sample = build_graph_sample(
        nodes=[
            {"node_id": "server:db", "kind": "server", "features": {"pressure": 1.0}},
            {"node_id": "application:api", "kind": "application", "features": {"pressure": 0.2}},
        ],
        edges=[{"source": "server:db", "target": "application:api", "weight": 1.0}],
        root_node="server:db",
    )
    result = train(TopologyGNN(), [sample], epochs=2)

    assert result["epochs"] == 2
    assert result["sample_count"] == 1
    assert result["loss"] >= 0


def test_gnn_fusion_returns_advisory_action():
    sample = build_graph_sample(
        nodes=[
            {"node_id": "server:db", "kind": "server", "features": {"pressure": 1.0, "chaos": 0.9}},
            {"node_id": "application:api", "kind": "application", "features": {"pressure": 0.2}},
        ],
        edges=[{"source": "server:db", "target": "application:api", "weight": 1.0}],
    )
    result = predict_action(sample)

    assert result["advisory_only"] is True
    assert result["action"] in {"restart_db", "scale_cluster", "failover", "do_nothing"}
