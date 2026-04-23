from __future__ import annotations

from app.modules.advisory_rules_engine.module import AdvisoryRulesEngineModule


def test_advisory_rules_engine_prioritizes_p1_when_entropy_and_incidents_are_high():
    module = AdvisoryRulesEngineModule()
    result = module.execute(
        {"entropy": 2.4, "incident_count": 8, "stability_state": "unstable"},
        {},
    )

    assert result["advisory"]["action"] == "investigate_root_cause"
    assert result["advisory"]["priority"] == "P1"
