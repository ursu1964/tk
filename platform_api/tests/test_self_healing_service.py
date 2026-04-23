from __future__ import annotations

from app.services.self_healing_service import SelfHealingService


def test_self_healing_report_marks_system_healthy_when_all_controls_agree(monkeypatch) -> None:
    service = SelfHealingService(db=object())

    monkeypatch.setattr(service.runtime, "get_deployment_readiness", lambda: {"overall_status": "ready", "checks": ["deployment readiness ok"], "release_gate_decision": "ALLOW"})
    monkeypatch.setattr(
        service.runtime,
        "get_observability_verification",
        lambda: {
            "overall_status": "ready",
            "ready": True,
            "checks": ["prometheus: ready", "grafana dashboard: ready", "alert visibility: ready"],
        },
    )
    monkeypatch.setattr(
        service.runtime,
        "get_ready",
        lambda: {"live": True, "ready": True, "db_ok": True, "worker_enabled": True, "provider_ok": True, "details": ["db ok"]},
    )
    monkeypatch.setattr(
        service.promotion_gate,
        "get_promotion_gate",
        lambda: {
            "ready": True,
            "release_gate_decision": "ALLOW",
            "blocking_checks": [],
        },
    )
    monkeypatch.setattr(
        service.rehearsal,
        "get_live_rollout_proof",
        lambda: {
            "ready": True,
            "rollback": {"success": True, "ready": True},
        },
    )
    monkeypatch.setattr(
        service,
        "_get_autonomy_service",
        lambda: type(
            "AutonomyStub",
            (),
            {"get_shadow_status": lambda self: {"release_gate_ready": True}},
        )(),
    )

    report = service.get_self_healing_report()

    assert report["overall_status"] == "healthy"
    assert report["detected_issue"]["type"] == "healthy"
    assert report["fix_proposal"]["status"] == "not_required"
    assert report["final_status"] == "RESOLVED"
    assert report["rollback"]["available"] is True


def test_self_healing_report_flags_promotion_gate_failure(monkeypatch) -> None:
    service = SelfHealingService(db=object())

    monkeypatch.setattr(service.runtime, "get_deployment_readiness", lambda: {"overall_status": "not_ready", "checks": ["deployment readiness failed"], "release_gate_decision": "BLOCK"})
    monkeypatch.setattr(service.runtime, "get_observability_verification", lambda: {"overall_status": "not_ready", "ready": False, "checks": ["prometheus: not_ready"]})
    monkeypatch.setattr(service.runtime, "get_ready", lambda: {"live": True, "ready": False, "db_ok": False, "worker_enabled": True, "provider_ok": True, "details": ["database connectivity failed"]})
    monkeypatch.setattr(service.promotion_gate, "get_promotion_gate", lambda: {"ready": False, "release_gate_decision": "BLOCK", "blocking_checks": ["deployment readiness: not_ready"]})
    monkeypatch.setattr(service.rehearsal, "get_live_rollout_proof", lambda: {"ready": False, "rollback": {"success": False, "ready": False}})
    monkeypatch.setattr(
        service,
        "_get_autonomy_service",
        lambda: type(
            "AutonomyStub",
            (),
            {"get_shadow_status": lambda self: {"release_gate_ready": False}},
        )(),
    )

    report = service.get_self_healing_report()

    assert report["overall_status"] == "needs_attention"
    assert report["detected_issue"]["type"] == "promotion_gate_failure"
    assert report["fix_proposal"]["status"] == "proposed"
    assert report["fix_proposal"]["approval_required"] is True
    assert any(step["stage"] == "approve" and step["status"] == "pending" for step in report["workflow"])
    assert report["final_status"] == "FAILED"
    assert report["rollback"]["executed"] is False
    assert "promotion gate" in report["action_taken"]["remediation_applied"].lower()
