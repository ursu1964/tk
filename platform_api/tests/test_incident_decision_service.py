from __future__ import annotations

from uuid import uuid4

from app.services import decision_service as service_module
from app.services.decision_service import build_decision_for_incident


class _FakeDB:
    def __init__(self) -> None:
        self.added: list[object] = []
        self.statements: list[tuple[str, dict]] = []
        self.committed = False

    def add(self, obj) -> None:
        self.added.append(obj)

    def commit(self) -> None:
        self.committed = True

    def refresh(self, obj) -> None:
        return None

    def execute(self, statement, params):
        self.statements.append((str(statement), dict(params)))
        return None


def _incident_detail(priority: int = 1) -> dict:
    incident_id = str(uuid4())
    return {
        "sys_id": incident_id,
        "number": f"INC-{incident_id[:8]}",
        "priority": priority,
        "correlation_id": f"corr-{incident_id[:8]}",
        "breach_risk": {"score": 0.91, "label": "critical"},
        "correlation_confidence": [{"score": 0.89}, {"score": 0.84}],
        "execution_context": {
            "incident_id": incident_id,
            "correlation_id": f"corr-{incident_id[:8]}",
            "environment": "prod",
            "priority": priority,
            "related_servers": ["db-prod-01", "api-prod-01"],
            "related_applications": ["payments"],
            "related_events": ["evt-1", "evt-2"],
        },
    }


def test_incident_decision_preview_requires_approval_for_prod_p1() -> None:
    result = build_decision_for_incident(None, _incident_detail(priority=1), persist=False)

    assert result["incident_id"]
    assert result["approval_required"] is True
    assert result["advisory_only"] is True
    assert result["policy"]["decision"] == "require_approval"
    assert result["recommended_action"] in {"escalate", "reroute_traffic"}


def test_incident_decision_persists_record_and_audit_event(monkeypatch) -> None:
    captured: list[dict] = []

    def fake_emit_runtime_event(db, **event):
        captured.append(event)
        return {"status": "recorded", "event": event}

    monkeypatch.setattr(service_module, "emit_runtime_event", fake_emit_runtime_event)

    db = _FakeDB()
    result = build_decision_for_incident(db, _incident_detail(priority=2), persist=True, emit_event=True)

    assert db.committed is True
    assert db.added
    assert any(obj.__class__.__name__ == "DecisionRecord" for obj in db.added)
    assert any(obj.__class__.__name__ == "DecisionAuditEvent" for obj in db.added)
    assert captured
    assert captured[0]["event_type"] == "DecisionReady"
    assert result["record"] is not None
    assert result["audit_event"] is not None

