from __future__ import annotations

from datetime import datetime, timezone
from types import SimpleNamespace
from uuid import uuid4

import app.services.autonomy_service as autonomy_service_module
from app.models.autonomy_shadow_decision import AutonomyShadowDecision
from app.services.autonomy_service import AutonomyService


def _make_service() -> AutonomyService:
    service = AutonomyService(db=object(), tenant_id="tenant-a")
    service.analytics_service.get_summary = lambda: {
        "total_pressure": 55,
        "total_open_incidents": 4,
        "total_sla_breaches": 1,
        "top_hotspot_server": "srv-1",
    }
    service.health_service.get_ready = lambda: {"ready": True, "provider_ok": True, "worker_enabled": True}
    service.ml_service.build_insights = lambda record=False: {
        "forecast": {"points": [{"value": 48.0}], "peak": 52.0, "trend": 0.4},
        "anomaly": {"score": 0.2, "level": "low"},
        "policy": {"recommendations": []},
        "mlops_prediction": None,
    }
    service.tenant_repo.get = lambda tenant_id: SimpleNamespace(config={"allowed_actions": ["restart_service", "scale_resource"]})
    return service


def test_preview_decision_persists_shadow_records(monkeypatch) -> None:
    service = _make_service()
    persisted: list[AutonomyShadowDecision] = []

    monkeypatch.setattr(
        autonomy_service_module,
        "build_decision_preview",
        lambda context, policy_gateway=None: {
            "context": context,
            "decisions": [
                {
                    "action": "restart_service",
                    "status": "approved",
                    "rank": 1,
                    "score": 0.91,
                    "policy_result": "ALLOW",
                    "reason": "safe",
                },
                {
                    "action": "scale_resource",
                    "status": "requires_approval",
                    "rank": 2,
                    "score": 0.62,
                    "policy_result": "REQUIRES_APPROVAL",
                    "reason": "approval needed",
                },
            ],
            "summary": ["one", "two", "three", "four"],
        },
    )
    monkeypatch.setattr(
        autonomy_service_module,
        "AutonomyShadowDecision",
        lambda **kwargs: SimpleNamespace(
            id=uuid4(),
            created_at=datetime.now(timezone.utc),
            **kwargs,
        ),
    )
    monkeypatch.setattr(service.repo, "create_shadow_decision", lambda row: persisted.append(row) or row)
    monkeypatch.setattr(
        service,
        "_ensure_pending_approval",
        lambda action, context: SimpleNamespace(
            id=uuid4(),
            action=action,
            risk="medium",
            status="pending",
            reason="approval needed",
            decided_by=None,
            decision_note=None,
            created_at=datetime.now(timezone.utc),
            decided_at=None,
            context=context,
        ),
    )

    result = service.preview_decision({"incident_id": "INC-1"})

    assert result["shadow_decisions"]
    assert len(persisted) == 2
    assert persisted[0].decision_kind == "preview"
    assert persisted[1].decision_kind == "preview"
    assert result["shadow_decisions"][0]["status"] == "approved"
    assert result["shadow_decisions"][1]["approval_required"] is True


def test_shadow_status_computes_release_gate(monkeypatch) -> None:
    service = _make_service()
    now = datetime.now(timezone.utc)
    decisions = []
    for index in range(10):
        status = "approved" if index < 7 else "blocked" if index == 9 else "requires_approval"
        decisions.append(
            SimpleNamespace(
                id=uuid4(),
                tenant_id="tenant-a",
                incident_id=f"INC-{index}",
                action="restart_service" if index % 2 == 0 else "scale_resource",
                decision_kind="preview",
                mode="shadow",
                status=status,
                rank=index + 1,
                score=0.7 + (index * 0.01),
                confidence=0.7 + (index * 0.01),
                policy_result="ALLOW" if status == "approved" else "REQUIRES_APPROVAL" if status == "requires_approval" else "BLOCKED",
                approval_required=status == "requires_approval",
                advisory_only=status != "approved",
                reason="shadow reason",
                context={"incident_id": f"INC-{index}"},
                decision={"action": "restart_service"},
                created_at=now,
            )
        )

    monkeypatch.setattr(service.repo, "list_shadow_decisions", lambda limit=50: decisions[:limit])

    result = service.get_shadow_status(limit=10)

    assert result["shadow_mode"] is True
    assert result["decision_count"] == 10
    assert result["approved_count"] == 7
    assert result["requires_approval_count"] == 2
    assert result["blocked_count"] == 1
    assert result["release_gate_ready"] is True
    assert result["gate_status"] == "ready"
