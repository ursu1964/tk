from __future__ import annotations

from app.domain.autonomy.action_contracts import ActionDecision, ActionSpec, ActionSource, ExecutionEnvelope
from app.runtime.autonomy.action_registry import ACTIONS
from app.runtime.autonomy.policy_engine import evaluate_policy, evaluate_risk


class PolicyGateway:
    def build_spec(self, *, action: str, source_module: ActionSource = "autonomy", version: str = "v1") -> ActionSpec:
        meta = ACTIONS.get(action, {"type": "job", "risk": "low", "label": action})
        return ActionSpec(
            action=action,
            type=meta["type"],
            risk=meta["risk"],
            rollback_capable=bool(meta.get("rollback_capable", False)),
            source_module=source_module,
            version=version,
            label=meta.get("label"),
        )

    def evaluate(self, *, action: str, context: dict, source_module: ActionSource = "autonomy", version: str = "v1") -> ActionDecision:
        spec = self.build_spec(action=action, source_module=source_module, version=version)
        policy_result = evaluate_policy(action, context)
        risk = evaluate_risk(context)
        if policy_result is True:
            allowed = True
            requires_approval = False
        elif policy_result == "REQUIRES_APPROVAL":
            allowed = False
            requires_approval = True
        else:
            allowed = False
            requires_approval = False

        reason = self._reason(action=action, policy_result=policy_result, context=context)
        return ActionDecision(
            action=spec.action,
            type=spec.type,
            risk=risk["risk_level"],
            source_module=source_module,
            version=version,
            policy_result=policy_result,
            allowed=allowed,
            requires_approval=requires_approval,
            reason=reason,
            context={
                "policy_result": policy_result,
                "risk_score": risk["risk_score"],
                "risk_level": risk["risk_level"],
                "allowed": risk["allowed"],
                "requires_approval": risk["requires_approval"],
            },
        )

    def _reason(self, *, action: str, policy_result: str | bool | None, context: dict) -> str:
        environment = context.get("environment", "local")
        if policy_result is True:
            return f"{action} is allowed under the current guardrails."
        if policy_result == "REQUIRES_APPROVAL":
            return f"{action} requires human approval because the action is higher risk."
        return f"{action} is blocked in {environment}."

    def build_envelope(
        self,
        *,
        action: str,
        context: dict,
        source_module: ActionSource = "autonomy",
        version: str = "v1",
        approved: bool = False,
        actor: str | None = None,
    ) -> ExecutionEnvelope:
        decision = self.evaluate(action=action, context=context, source_module=source_module, version=version)
        return ExecutionEnvelope(
            action=decision.action,
            type=decision.type,
            source_module=decision.source_module,
            version=decision.version,
            policy_result=decision.policy_result,
            allowed=decision.allowed,
            requires_approval=decision.requires_approval,
            approved=approved,
            actor=actor,
            reason=decision.reason,
            context=decision.context,
            policy_context={
                "environment": context.get("environment", "local"),
                "policy_version": version,
            },
        )
