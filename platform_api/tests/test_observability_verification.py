from __future__ import annotations

from app.services.runtime_health_service import RuntimeHealthService


def test_observability_verification_requires_dashboard_and_alert_visibility(monkeypatch) -> None:
    service = RuntimeHealthService(db=object())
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
    monkeypatch.setattr(
        service.prometheus,
        "active_alerts",
        lambda: {"available": True, "active": 1, "firing": 0, "source": "prometheus"},
    )
    monkeypatch.setattr(service, "_probe_json", lambda base_url, path: {"available": True, "status": "available", "details": {"ok": True}})

    result = service.get_observability_verification()

    assert result["overall_status"] == "ready"
    assert result["ready"] is True
    assert result["prometheus"]["ready"] is True
    assert result["dashboard"]["dashboard_ready"] is True
    assert result["alerts"]["alerts_ready"] is True
    assert "prometheus: ready" in result["checks"]
