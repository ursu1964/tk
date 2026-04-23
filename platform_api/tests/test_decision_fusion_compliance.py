from __future__ import annotations

from app.ai.compliance import build_audit_record, evaluate_policy_rules, persist_audit_record
from app.ai.decision import decide


class _FakeDB:
    def __init__(self) -> None:
        self.statements: list[tuple[str, dict]] = []
        self.committed = False

    def execute(self, statement, params):
        self.statements.append((str(statement), dict(params)))
        return None

    def commit(self) -> None:
        self.committed = True


def test_rl_swarm_decision_fusion_applies_production_p1_policy() -> None:
    decision = decide(
        {
            "incident_id": "inc-1",
            "environment": "prod",
            "priority": 1,
            "risk": "low",
            "chaos_score": 0.61,
            "pressure": 87,
            "trace_id": "trace-1",
            "correlation_id": "corr-1",
        },
        {
            "preferred_action": "restart_service",
            "confidence": 0.7,
            "advisory_only": True,
            "approval_required": False,
            "reason": "observe and validate",
        },
        agents=[],
    )

    assert decision["action"] == "restart_service"
    assert decision["policy"]["decision"] == "require_approval"
    assert decision["approval_required"] is True
    assert "restart_service" in decision["alternatives"]
    assert decision["fusion"]["selected"]["action"] == "restart_service"


def test_audit_record_builds_and_persists_with_fake_db() -> None:
    audit_record = build_audit_record(
        incident_id="inc-2",
        action="restart_service",
        alternatives=["restart_service", "do_nothing"],
        confidence=0.83,
        context={"incident_id": "inc-2", "environment": "prod", "priority": 1, "trace_id": "trace-2", "correlation_id": "corr-2"},
        policy={"decision": "require_approval", "policy_id": "prod_p1_human_approval", "severity": "high", "enforcement_mode": "mandatory", "applied_rules": [], "reason": "approval required"},
        chosen_action="restart_service",
        trace_id="trace-2",
        correlation_id="corr-2",
    )

    assert audit_record["input_hash"]
    assert audit_record["output_hash"]
    assert audit_record["trace_id"] == "trace-2"

    db = _FakeDB()
    result = persist_audit_record(db, audit_record=audit_record)

    assert result["status"] == "recorded"
    assert db.committed is True
    assert db.statements
    assert "audit_logs" in db.statements[0][0]


def test_policy_rules_require_human_approval_for_prod_p1() -> None:
    policy = evaluate_policy_rules({"environment": "prod", "priority": 1, "risk": "low"}, "restart_service")

    assert policy["decision"] == "require_approval"
    assert policy["policy_id"] == "prod_p1_human_approval"
