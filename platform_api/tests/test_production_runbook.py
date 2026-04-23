from __future__ import annotations

from app.domain.reporting import build_production_runbook


def test_production_runbook_includes_core_safety_sections():
    runbook = build_production_runbook()

    assert runbook["operating_mode"] == "controlled_evolution_mode"
    assert "P1" in {item["severity"] for item in runbook["incident_classification"]}
    assert "no execution without approval" in runbook["safety_guarantees"]
    assert "disable autonomy" in runbook["emergency_procedure"]
