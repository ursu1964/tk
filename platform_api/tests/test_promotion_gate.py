from __future__ import annotations

from app.services.promotion_gate_service import PromotionGateService


def test_promotion_gate_allows_only_when_all_release_layers_agree(monkeypatch) -> None:
    service = PromotionGateService(db=object())

    monkeypatch.setattr(
        service.runtime,
        "get_deployment_readiness",
        lambda: {
            "overall_status": "ready",
            "checks": ["deployment readiness ok"],
            "release_gate_decision": "ALLOW",
        },
    )
    monkeypatch.setattr(
        service.runtime,
        "get_observability_verification",
        lambda: {
            "overall_status": "ready",
            "ready": True,
            "prometheus": {"ready": True, "metrics": {}},
            "dashboard": {
                "grafana": {"available": True, "status": "available", "details": {}},
                "dashboard_ready": True,
                "dashboard_path": "/d/platform-overview",
            },
            "alerts": {
                "prometheus_alerts": {"available": True, "active": 0, "firing": 0, "source": "prometheus"},
                "alertmanager": {"available": False, "status": "not_configured", "details": {}},
                "alerts_ready": True,
            },
            "checks": ["prometheus: ready", "grafana dashboard: ready", "alert visibility: ready"],
            "release_gate_ready": True,
        },
    )
    monkeypatch.setattr(
        service.runtime,
        "get_production_verification",
        lambda: {
            "overall_status": "ready",
            "ready": True,
            "deployment_readiness": {"release_gate_decision": "ALLOW"},
            "runtime_health": {"ready": True},
            "observability": {"ready": True},
            "checks": ["deployment readiness: ready", "runtime health: ready", "observability: ready"],
            "release_gate_decision": "ALLOW",
        },
    )
    monkeypatch.setattr(
        service.rehearsal,
        "get_live_rollout_proof",
        lambda: {
            "overall_status": "ready",
            "ready": True,
            "rehearsal": {"ready": True},
            "observability": {"ready": True},
            "smoke": {"approved": True, "error_rate": 0.0, "subset": [], "action": "scale_resource", "message": "ok"},
            "rollback": {"success": True, "status": "verified", "message": "ok"},
            "checks": ["canary smoke approved", "rollback verified", "observability ready"],
            "release_gate_ready": True,
            "release_gate_decision": "ALLOW",
        },
    )
    monkeypatch.setattr(
        service.autonomy,
        "get_shadow_status",
        lambda limit=50: {
            "shadow_mode": True,
            "window_days": 30,
            "decision_count": 12,
            "approved_count": 8,
            "requires_approval_count": 2,
            "blocked_count": 2,
            "average_confidence": 0.72,
            "approval_rate": 0.6667,
            "block_rate": 0.1667,
            "advisory_rate": 0.0,
            "release_gate_ready": True,
            "gate_status": "ready",
            "gate_reason": "Shadow-mode KPIs meet the minimum acceptance thresholds.",
            "thresholds": {
                "min_decisions": 10,
                "min_approval_rate": 0.6,
                "max_block_rate": 0.2,
                "min_confidence": 0.5,
            },
            "recent_decisions": [],
        },
    )

    result = service.get_promotion_gate()

    assert result["overall_status"] == "ready"
    assert result["ready"] is True
    assert result["release_gate_decision"] == "ALLOW"
    assert result["deployment_readiness"]["release_gate_decision"] == "ALLOW"
    assert result["live_rollout_proof"]["release_gate_decision"] == "ALLOW"
    assert result["shadow_status"]["release_gate_ready"] is True


def test_promotion_gate_blocks_when_shadow_gate_fails(monkeypatch) -> None:
    service = PromotionGateService(db=object())

    monkeypatch.setattr(service.runtime, "get_deployment_readiness", lambda: {"overall_status": "ready", "checks": [], "release_gate_decision": "ALLOW"})
    monkeypatch.setattr(
        service.runtime,
        "get_observability_verification",
        lambda: {"overall_status": "ready", "ready": True, "prometheus": {"ready": True, "metrics": {}}, "dashboard": {"grafana": {"available": True, "status": "available", "details": {}}, "dashboard_ready": True, "dashboard_path": "/d/platform-overview"}, "alerts": {"prometheus_alerts": {"available": True, "active": 0, "firing": 0, "source": "prometheus"}, "alertmanager": {"available": False, "status": "not_configured", "details": {}}, "alerts_ready": True}, "checks": [], "release_gate_ready": True},
    )
    monkeypatch.setattr(service.runtime, "get_production_verification", lambda: {"overall_status": "ready", "ready": True, "deployment_readiness": {"release_gate_decision": "ALLOW"}, "runtime_health": {"ready": True}, "observability": {"ready": True}, "checks": [], "release_gate_decision": "ALLOW"})
    monkeypatch.setattr(
        service.rehearsal,
        "get_live_rollout_proof",
        lambda: {"overall_status": "ready", "ready": True, "rehearsal": {"ready": True}, "observability": {"ready": True}, "smoke": {"approved": True, "error_rate": 0.0, "subset": [], "action": "scale_resource", "message": "ok"}, "rollback": {"success": True, "status": "verified", "message": "ok"}, "checks": [], "release_gate_ready": True, "release_gate_decision": "ALLOW"},
    )
    monkeypatch.setattr(
        service.autonomy,
        "get_shadow_status",
        lambda limit=50: {
            "shadow_mode": True,
            "window_days": 30,
            "decision_count": 2,
            "approved_count": 1,
            "requires_approval_count": 1,
            "blocked_count": 0,
            "average_confidence": 0.4,
            "approval_rate": 0.5,
            "block_rate": 0.0,
            "advisory_rate": 0.0,
            "release_gate_ready": False,
            "gate_status": "monitoring",
            "gate_reason": "Shadow-mode KPIs do not yet meet the release gate.",
            "thresholds": {
                "min_decisions": 10,
                "min_approval_rate": 0.6,
                "max_block_rate": 0.2,
                "min_confidence": 0.5,
            },
            "recent_decisions": [],
        },
    )

    result = service.get_promotion_gate()

    assert result["overall_status"] == "not_ready"
    assert result["ready"] is False
    assert result["release_gate_decision"] == "BLOCK"
    assert "shadow mode gate: not_ready" in result["blocking_checks"]
