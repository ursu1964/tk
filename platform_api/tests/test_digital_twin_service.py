from __future__ import annotations

from app.services.digital_twin_service import DigitalTwinService


def test_digital_twin_service_runs_scenario():
    service = DigitalTwinService()
    result = service.run(scenario="db_outage", steps=3)

    assert result["scenario"] == "db_outage"
    assert len(result["history"]) == 3
    assert result["final_state"]["time"] == 3
    assert result["metrics"]["max_incidents"] >= 0
