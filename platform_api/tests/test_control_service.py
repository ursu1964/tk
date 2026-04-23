from __future__ import annotations

import uuid

from app.services import control_service as control_service_module
from app.services.control_service import ControlService


def _make_service():
    service = ControlService(db=object(), tenant_id="tenant-a")
    service.decision_service.get_decision = lambda incident_id, tenant_id=None: {
        "recommended_action": "restart_service",
        "confidence": 0.92,
        "policy": {"decision": "allow"},
        "approval_required": False,
        "advisory_only": False,
        "execution_context": {
            "incident_id": str(incident_id),
            "tenant_id": tenant_id or "tenant-a",
            "environment": "dev",
            "priority": 3,
        },
    }
    service.incident_detail_service.get_incident_detail = lambda incident_id, tenant_id=None: {
        "sys_id": incident_id,
        "number": "INC001",
        "execution_context": {
            "incident_id": str(incident_id),
            "tenant_id": tenant_id or "tenant-a",
            "environment": "dev",
            "priority": 3,
        },
    }
    return service


def test_control_service_blocks_manual_required(monkeypatch) -> None:
    service = _make_service()
    incident_id = str(uuid.uuid4())
    events: list[str] = []

    monkeypatch.setattr(control_service_module, "safety_check", lambda context, decision: {"allowed": False, "mode": "manual_required", "reason": "approval required"})
    monkeypatch.setattr(service, "_persist_action", lambda **kwargs: {**kwargs, "id": "control-1", "tenant_id": "tenant-a", "incident_id": kwargs["incident_id"], "created_at": "2026-04-22T00:00:00+00:00"})
    monkeypatch.setattr(service, "_emit", lambda event_type, **kwargs: events.append(event_type))

    result = service.execute({"incident_id": incident_id, "tenant_id": "tenant-a"})

    assert result["status"] == "manual_required"
    assert "ControlActionPendingApproval" in events


def test_control_service_executes_and_records_completion(monkeypatch) -> None:
    service = _make_service()
    incident_id = str(uuid.uuid4())
    events: list[str] = []

    monkeypatch.setattr(control_service_module, "safety_check", lambda context, decision: {"allowed": True, "mode": "auto", "reason": "ok"})
    monkeypatch.setattr(control_service_module, "run_canary", lambda action, context, decision=None: {"approved": True, "error_rate": 0.01, "subset": ["srv-1"], "action": action, "message": "ok"})
    monkeypatch.setattr(control_service_module, "execute_action", lambda action, context: {"success": True, "status": "executed", "message": "done", "action": action})
    monkeypatch.setattr(control_service_module, "collect_metrics", lambda context, action, phase, execution_result=None: {"sla": 0.9 if phase == "before" else 0.93, "incident_count": 2 if phase == "before" else 1, "latency": 120.0 if phase == "before" else 110.0})
    monkeypatch.setattr(control_service_module, "verify", lambda context, metrics: {"status": "success", "reason": "ok"})
    monkeypatch.setattr(control_service_module, "rollback_action", lambda action, context, execution_result=None: {"success": True, "status": "reverted"})
    monkeypatch.setattr(service, "_persist_action", lambda **kwargs: {**kwargs, "id": "control-2", "tenant_id": "tenant-a", "incident_id": kwargs["incident_id"], "created_at": "2026-04-22T00:00:00+00:00"})
    monkeypatch.setattr(service, "_emit", lambda event_type, **kwargs: events.append(event_type))

    result = service.execute({"incident_id": incident_id, "tenant_id": "tenant-a"})

    assert result["status"] == "executed"
    assert "ControlActionCompleted" in events
