from __future__ import annotations

from app.services.runtime_health_service import RuntimeHealthService


def test_deployment_readiness_exposes_release_gate_decision(monkeypatch) -> None:
    service = RuntimeHealthService(db=object())
    monkeypatch.setattr(service.repo, "check_db", lambda: True)
    monkeypatch.setattr(service, "_provider_ok", lambda: True)
    monkeypatch.setattr(service, "_temporal_ok", lambda: True)

    result = service.get_deployment_readiness()

    assert result["overall_status"] == "ready"
    assert result["release_gate_decision"] == "ALLOW"
