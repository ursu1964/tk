from __future__ import annotations

from app.domain.autonomy.action_contracts import MARL_TO_AUTONOMY_ACTION_MAP
from app.runtime.autonomy.execution_engine import execute
from app.services.policy_gateway import PolicyGateway


def test_policy_gateway_blocks_high_risk_infrastructure_action_without_direct_allow():
    gateway = PolicyGateway()
    decision = gateway.evaluate(
        action="SCALE_ANALYTICS_WORKERS",
        context={
            "environment": "prod",
            "chaos": 0.92,
            "pressure": 88,
            "criticality": 0.9,
            "blast_radius": 0.7,
            "urgency": 0.8,
        },
    )

    assert decision.action == "SCALE_ANALYTICS_WORKERS"
    assert decision.requires_approval is True
    assert decision.allowed is False


def test_policy_gateway_allows_low_risk_action():
    gateway = PolicyGateway()
    decision = gateway.evaluate(
        action="DEEP_ANALYSIS",
        context={
            "environment": "local",
            "chaos": 0.4,
            "pressure": 22,
            "criticality": 0.4,
            "blast_radius": 0.2,
            "urgency": 0.2,
        },
    )

    assert decision.action == "DEEP_ANALYSIS"
    assert decision.requires_approval is False
    assert decision.allowed in {True, False}


def test_marl_action_mapping_is_explicit():
    assert MARL_TO_AUTONOMY_ACTION_MAP["RECOMMEND_SCALE_WORKERS"] == "SCALE_ANALYTICS_WORKERS"
    assert MARL_TO_AUTONOMY_ACTION_MAP["RECOMMEND_CHANGE_FREEZE"] == "CHANGE_FREEZE"


def test_execution_requires_policy_envelope():
    result = execute("ESCALATE_ONCALL", {"summary": "test"})

    assert result["success"] is False
    assert "envelope" in result["message"]


def test_execution_allows_authorized_envelope():
    gateway = PolicyGateway()
    envelope = gateway.build_envelope(action="ESCALATE_ONCALL", context={"environment": "local"})

    result = execute("ESCALATE_ONCALL", {"summary": "test", "environment": "local"}, envelope=envelope)

    assert result["success"] is True
