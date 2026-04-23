from __future__ import annotations

from app.services.runtime_health_service import RuntimeHealthService


def test_production_verification_requires_deployment_runtime_and_observability(monkeypatch) -> None:
    service = RuntimeHealthService(db=object())
    monkeypatch.setattr(service.repo, "check_db", lambda: True)
    monkeypatch.setattr(service, "_provider_ok", lambda: True)
    monkeypatch.setattr(service, "_temporal_ok", lambda: True)
    monkeypatch.setattr(
        service.prometheus,
        "live_metrics",
        lambda: {
            "available": True,
            "source": "prometheus",
            "cpu": 0.12,
            "memory": 0.34,
            "latency_p95": 0.18,
            "error_rate": 0.01,
            "request_rate": 3.0,
        },
    )
    monkeypatch.setattr(service.prometheus, "active_alerts", lambda: {"available": True, "active": 0, "firing": 0, "source": "prometheus"})
    monkeypatch.setattr(service, "_probe_json", lambda base_url, path: {"available": True, "status": "available", "details": {"ok": True}})

    result = service.get_production_verification()

    assert result["overall_status"] == "ready"
    assert result["ready"] is True
    assert result["deployment_readiness"]["overall_status"] == "ready"
    assert result["runtime_health"]["ready"] is True
    assert result["observability"]["ready"] is True
    assert result["release_gate_decision"] == "ALLOW"
    assert "deployment readiness: ready" in result["checks"]
