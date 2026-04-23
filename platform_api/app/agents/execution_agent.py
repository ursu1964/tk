from __future__ import annotations

from app.agents.core.base_agent import BaseAgent
from app.services.policy_gateway import PolicyGateway
from app.runtime.autonomy.execution_engine import execute


class ExecutionAgent(BaseAgent):
    name = "execution_agent"

    def execute_action(self, action: str, context: dict) -> dict:
        envelope = PolicyGateway().build_envelope(
            action=action,
            context=context,
            approved=bool(context.get("_approved", False)),
            actor=context.get("_actor"),
        )
        return execute(action, context, db=context.get("_db"), envelope=envelope)

    def process(self, event: dict) -> dict:
        payload = event.get("payload", {})
        return self.execute_action(payload.get("action", ""), payload.get("context", {}))
