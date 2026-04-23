from __future__ import annotations

from app.services.deployment_rehearsal_service import DeploymentRehearsalService


def test_live_rollout_proof_combines_smoke_and_rollback(monkeypatch) -> None:
    service = DeploymentRehearsalService()
    rehearsal = {
        "overall_status": "ready",
        "ready": True,
        "manifest_path": str(service.manifest_path),
        "checks": ["deployment ok"],
        "missing_checks": [],
        "kubectl": {"available": False, "ready": False, "check": "kubectl unavailable", "output": ""},
        "canary": {"ready": True, "checks": ["canary ok"], "missing_checks": [], "subset_ratio": 0.2, "expected_error_rate": 0.05},
        "rollback": {
            "ready": True,
            "checks": ["rollback ok"],
            "missing_checks": [],
            "rollback_command": "kubectl rollout undo deployment/platform-api -n ns-platform-core",
            "expected_recovery": "stable replicas restored",
        },
        "release_gate_ready": True,
    }
    monkeypatch.setattr(service, "get_rollout_rehearsal", lambda: rehearsal)
    monkeypatch.setattr(
        service._observability_service,
        "get_observability_verification",
        lambda: {
            "overall_status": "ready",
            "ready": True,
            "prometheus": {"ready": True, "metrics": {"available": True}},
            "dashboard": {"grafana": {"available": True, "status": "available", "details": {"ok": True}}, "dashboard_ready": True, "dashboard_path": "/d/platform-overview"},
            "alerts": {
                "prometheus_alerts": {"available": True, "active": 0, "firing": 0, "source": "prometheus"},
                "alertmanager": {"available": False, "status": "not_configured", "details": {}},
                "alerts_ready": True,
            },
            "checks": ["prometheus: ready", "grafana dashboard: ready", "alert visibility: ready"],
            "release_gate_ready": True,
        },
    )

    result = service.get_live_rollout_proof()

    assert result["overall_status"] == "ready"
    assert result["ready"] is True
    assert result["smoke"]["approved"] is True
    assert result["rollback"]["success"] is True
    assert result["release_gate_ready"] is True
    assert result["release_gate_decision"] == "ALLOW"
