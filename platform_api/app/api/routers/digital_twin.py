from __future__ import annotations

from fastapi import APIRouter, Query

from app.digital_twin.engine.state import TwinState
from app.digital_twin.integration import evaluate, inject_chaos, replay, validate_decision

from app.services.digital_twin_service import DigitalTwinService

router = APIRouter(prefix="/digital-twin", tags=["digital-twin"])


@router.get("/catalog")
def get_digital_twin_catalog() -> dict:
    service = DigitalTwinService()
    return {
        "modules": service.module_registry.describe(),
        "scenarios": ["db_outage", "cascading_failure"],
    }


@router.post("/run")
def run_digital_twin(
    scenario: str = Query(default="db_outage"),
    steps: int = Query(default=10, ge=1, le=100),
) -> dict:
    service = DigitalTwinService()
    return service.run(scenario=scenario, steps=steps)


@router.post("/compare")
def compare_digital_twin(
    baseline_scenario: str = Query(default="db_outage"),
    candidate_scenario: str = Query(default="cascading_failure"),
    steps: int = Query(default=10, ge=1, le=100),
) -> dict:
    service = DigitalTwinService()
    baseline = service.run(scenario=baseline_scenario, steps=steps)
    candidate = service.run(scenario=candidate_scenario, steps=steps)
    return service.compare(baseline, candidate)


@router.post("/validate")
def validate_digital_twin(payload: dict) -> dict:
    context = dict(payload.get("context") or {})
    decision = dict(payload.get("decision") or {})
    return validate_decision(context, decision)


@router.post("/chaos")
def chaos_digital_twin(payload: dict) -> dict:
    state = TwinState()
    state.servers = dict(payload.get("servers") or {})
    state.applications = dict(payload.get("applications") or {})
    state.incidents = list(payload.get("incidents") or [])
    state.metrics = dict(payload.get("metrics") or {})
    state.dependencies = dict(payload.get("dependencies") or {})
    state.entropy = float(payload.get("entropy", 0.0) or 0.0)
    state.time = int(payload.get("time", 0) or 0)
    chaotic = inject_chaos(state)
    return {
        "state": chaotic.snapshot(),
        "metrics": evaluate(chaotic),
    }


@router.post("/replay/{incident_id}")
def replay_digital_twin(incident_id: str, payload: dict) -> dict:
    timeline = list(payload.get("timeline") or [])
    state = replay(incident_id, timeline)
    return {
        "incident_id": incident_id,
        "state": state.snapshot(),
        "timeline": timeline,
    }
