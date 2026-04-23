from __future__ import annotations

import uuid
from sqlalchemy.orm import Session

from app.models.simulation_run import SimulationRun
from app.repositories.mlops_repository import MlopsRepository
from app.simulation.engine.simulation_runner import build_default_state, run_simulation
from app.simulation.evaluation.policy_tester import test_policy
from app.runtime.autonomy.decision_engine import decide


class SimulationService:
    def __init__(self, db: Session, tenant_id: str | None = None) -> None:
        self.db = db
        self.tenant_id = tenant_id or "default"

    def run(self, *, scenario_code: str, steps: int, chaos_intensity: float) -> dict:
        result = run_simulation(
            initial_state=build_default_state(),
            steps=steps,
            scenario_code=scenario_code,
            chaos_intensity=chaos_intensity,
            policy=decide,
        )

        row = SimulationRun(
            tenant_id=self.tenant_id,
            scenario_code=scenario_code,
            policy_code="autonomy.decide",
            chaos_intensity=chaos_intensity,
            steps=steps,
            initial_state=result["history"][0] if result["history"] else {},
            history=result["history"],
            metrics=result["metrics"],
            comparison={
                "ml_feedback": result["ml_feedback"],
                "runbook_feedback": result["runbook_feedback"],
            },
        )
        self.db.add(row)
        self.db.commit()
        self.db.refresh(row)
        return self._payload(row, result)

    def get_run(self, run_id: uuid.UUID) -> dict | None:
        row = (
            self.db.query(SimulationRun)
            .filter(SimulationRun.id == run_id, SimulationRun.tenant_id == self.tenant_id)
            .first()
        )
        if row is None:
            return None
        return self._payload(row)

    def compare(self, baseline_id: uuid.UUID, policy_id: uuid.UUID | None = None) -> dict | None:
        baseline = (
            self.db.query(SimulationRun)
            .filter(SimulationRun.id == baseline_id, SimulationRun.tenant_id == self.tenant_id)
            .first()
        )
        policy = (
            self.db.query(SimulationRun)
            .filter(SimulationRun.id == policy_id, SimulationRun.tenant_id == self.tenant_id)
            .first()
            if policy_id
            else None
        )
        if baseline is None:
            return None

        if policy is None:
            return {
                "baseline": self._payload(baseline),
                "comparison": baseline.comparison,
            }

        return {
            "baseline": self._payload(baseline),
            "policy": self._payload(policy),
            "delta": {
                "incident_reduction": round((policy.metrics.get("incident_reduction", 0) or 0) - (baseline.metrics.get("incident_reduction", 0) or 0), 4),
                "sla_improvement": round((policy.metrics.get("sla_improvement", 0) or 0) - (baseline.metrics.get("sla_improvement", 0) or 0), 4),
            },
        }

    def test_policy(self, *, scenario_code: str, steps: int, chaos_intensity: float) -> dict:
        result = run_simulation(
            initial_state=build_default_state(),
            steps=steps,
            scenario_code=scenario_code,
            chaos_intensity=chaos_intensity,
            policy=decide,
        )
        return {
            "metrics": result["metrics"],
            "runbook_feedback": result["runbook_feedback"],
            "ml_feedback": result["ml_feedback"],
        }

    def _payload(self, row: SimulationRun, result: dict | None = None) -> dict:
        history = result["history"] if result else row.history
        return {
            "id": str(row.id),
            "scenario_code": row.scenario_code,
            "policy_code": row.policy_code,
            "chaos_intensity": row.chaos_intensity,
            "steps": row.steps,
            "initial_state": row.initial_state,
            "history": history,
            "metrics": row.metrics,
            "comparison": row.comparison,
            "created_at": row.created_at.isoformat(),
        }
