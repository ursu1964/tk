from __future__ import annotations

from app.agents.core.base_agent import BaseAgent


class DiagnosisAgent(BaseAgent):
    name = "diagnosis_agent"

    def diagnose(self, context: dict) -> dict:
        affected = []
        if context.get("signals"):
            affected.extend(context["signals"])
        if context.get("zone") in {"CRITICAL", "ELEVATED"}:
            affected.append("shared service dependency tree")
        return {
            "root_cause": context.get("zone", "unknown"),
            "affected_services": affected or ["unknown"],
        }

    def process(self, event: dict) -> dict:
        return self.diagnose(event.get("payload", {}))
