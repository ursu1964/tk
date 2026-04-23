from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.evolution.guardrails import IMMUTABLE_RULES, kill_switch, system_instability_detected
from app.evolution.metadata import choose_strategy
from app.evolution.strategy import DecisionStrategy
from app.evolution.validation import validate_evolution
from app.models.evolution_guardrail import EvolutionGuardrail
from app.models.action_outcome import ActionOutcome
from app.models.evolution_log import EvolutionLog
from app.models.evolution_policy_suggestion import EvolutionPolicySuggestion
from app.models.evolution_state import EvolutionState
from app.models.evolution_strategy_snapshot import EvolutionStrategySnapshot
from app.simulation.service import SimulationService


class EvolutionService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.simulation = SimulationService(db)

    def _current_state(self) -> EvolutionState:
        state = self.db.query(EvolutionState).filter(EvolutionState.name == "autonomy").first()
        if state is None:
            state = EvolutionState(name="autonomy", enabled=True, version="v1", note="Initial evolution state")
            self.db.add(state)
            self.db.commit()
            self.db.refresh(state)
        return state

    def _ensure_guardrails(self) -> None:
        existing = {row.name for row in self.db.query(EvolutionGuardrail).all()}
        for name, description in [
            ("no_high_risk_autonomy_without_approval", "High-risk actions require approval."),
            ("no_infra_auto_scale_in_prod", "Infrastructure scaling is never automatic in prod."),
            ("no_disable_safety_policies", "Safety policies are immutable."),
        ]:
            if name not in existing:
                self.db.add(EvolutionGuardrail(name=name, description=description))
        if not self.db.query(EvolutionState).filter(EvolutionState.name == "autonomy").first():
            self.db.add(EvolutionState(name="autonomy", enabled=True, version="v1", note="Initial evolution state"))
        self.db.commit()

    def _record_log(
        self,
        *,
        component: str,
        version_from: str,
        version_to: str,
        change: dict,
        outcome: dict,
    ) -> EvolutionLog:
        row = EvolutionLog(
            component=component,
            version_from=version_from,
            version_to=version_to,
            change=change,
            outcome=outcome,
        )
        self.db.add(row)
        self.db.commit()
        self.db.refresh(row)
        return row

    def _record_outcome(self, *, action: str, context: dict, outcome: dict) -> ActionOutcome:
        row = ActionOutcome(action=action, context=context, outcome=outcome)
        self.db.add(row)
        self.db.commit()
        self.db.refresh(row)
        return row

    def _strategy_candidates(self) -> list[dict]:
        return [
            {"strategy_code": "decision_strategy_v1", "version": "v1", "weights": {"chaos": 0.4, "anomaly": 0.3, "pressure": 0.3}, "score": 0.0},
            {"strategy_code": "decision_strategy_v2", "version": "v2", "weights": {"chaos": 0.45, "anomaly": 0.25, "pressure": 0.3}, "score": 0.0},
            {"strategy_code": "decision_strategy_v3", "version": "v3", "weights": {"chaos": 0.5, "anomaly": 0.25, "pressure": 0.25}, "score": 0.0},
        ]

    def evaluate_strategies(
        self,
        scenario_code: str = "degradation",
        steps: int = 30,
        chaos_intensity: float = 0.5,
        exploration_rate: float = 0.1,
    ) -> dict:
        self._ensure_guardrails()
        state = self._current_state()
        baseline = self.simulation.run(scenario_code=scenario_code, steps=steps, chaos_intensity=chaos_intensity)
        candidates = self._strategy_candidates()
        strategy = DecisionStrategy()
        evaluated = []

        for item in candidates:
            strategy.weights = dict(item["weights"])
            simulation = self.simulation.run(scenario_code=scenario_code, steps=steps, chaos_intensity=chaos_intensity)
            score = strategy.score({"chaos_score": float(simulation["metrics"].get("incident_reduction", 0.0)), "ml_anomaly_score": float(simulation["metrics"].get("sla_improvement", 0.0)), "pressure": 50})
            item["score"] = score
            item["outcome"] = simulation["metrics"]
            evaluated.append(item)

        selected = choose_strategy(evaluated, exploration_rate=max(0.0, min(1.0, exploration_rate)))
        validation = validate_evolution(outcome=selected.get("outcome", {}), guardrails_ok=selected.get("score", 0.0) > 0)

        adapted_strategy = DecisionStrategy(weights=dict(selected.get("weights", {})))
        adapted_weights = adapted_strategy.update(selected.get("outcome", {})) if validation["accepted"] else dict(selected.get("weights", {}))

        snapshot = EvolutionStrategySnapshot(
            component="decision_agent",
            strategy_code=selected.get("strategy_code", "decision_strategy_v1"),
            version=selected.get("version", "v1"),
            weights=adapted_weights,
            metrics=selected.get("outcome", {}),
            status="validated" if validation["accepted"] else "candidate",
            score=float(selected.get("score", 0.0)),
        )
        self.db.add(snapshot)
        self.db.commit()
        self.db.refresh(snapshot)

        suggestion = EvolutionPolicySuggestion(
            component="decision_agent",
            suggestion_code=f"sg-{snapshot.id}",
            suggestion=f"Update decision weights toward {selected.get('strategy_code', 'candidate')}.",
            expected_gain=float(selected.get("score", 0.0)),
            risk="low",
            status="pending",
            context={"strategy": selected, "validation": validation},
        )
        self.db.add(suggestion)
        self.db.commit()
        self.db.refresh(suggestion)

        self._record_log(
            component="decision_agent",
            version_from=state.version,
            version_to=str(snapshot.version),
            change={
                "strategy_code": snapshot.strategy_code,
                "weights": snapshot.weights,
                "exploration_rate": exploration_rate,
                "validation": validation,
            },
            outcome=selected.get("outcome", {}),
        )

        self._record_outcome(
            action=snapshot.strategy_code,
            context={
                "scenario_code": scenario_code,
                "steps": steps,
                "chaos_intensity": chaos_intensity,
                "exploration_rate": exploration_rate,
            },
            outcome={
                "baseline": baseline["metrics"],
                "selected": selected.get("outcome", {}),
                "validation": validation,
                "adapted_weights": adapted_weights,
            },
        )

        return {
            "baseline": baseline["metrics"],
            "evaluated": evaluated,
            "selected": selected,
            "validation": validation,
            "strategy_snapshot": {
                "id": str(snapshot.id),
                "component": snapshot.component,
                "strategy_code": snapshot.strategy_code,
                "version": snapshot.version,
                "weights": snapshot.weights,
                "score": snapshot.score,
                "status": snapshot.status,
            },
            "suggestion": {
                "id": str(suggestion.id),
                "suggestion_code": suggestion.suggestion_code,
                "suggestion": suggestion.suggestion,
                "expected_gain": suggestion.expected_gain,
                "risk": suggestion.risk,
                "status": suggestion.status,
                "context": suggestion.context,
            },
        }

    def list_overview(self) -> dict:
        strategies = self.db.query(EvolutionStrategySnapshot).order_by(EvolutionStrategySnapshot.created_at.desc()).all()
        suggestions = self.db.query(EvolutionPolicySuggestion).order_by(EvolutionPolicySuggestion.created_at.desc()).all()
        states = self.db.query(EvolutionState).order_by(EvolutionState.updated_at.desc()).all()
        logs = self.db.query(EvolutionLog).order_by(EvolutionLog.created_at.desc()).all()
        outcomes = self.db.query(ActionOutcome).order_by(ActionOutcome.created_at.desc()).all()
        return {
            "states": [
                {
                    "name": item.name,
                    "enabled": item.enabled,
                    "version": item.version,
                    "updated_at": item.updated_at.isoformat(),
                    "note": item.note,
                }
                for item in states
            ],
            "strategies": [
                {
                    "id": str(item.id),
                    "component": item.component,
                    "strategy_code": item.strategy_code,
                    "version": item.version,
                    "weights": item.weights,
                    "metrics": item.metrics,
                    "status": item.status,
                    "score": item.score,
                    "created_at": item.created_at.isoformat(),
                }
                for item in strategies
            ],
            "suggestions": [
                {
                    "id": str(item.id),
                    "component": item.component,
                    "suggestion_code": item.suggestion_code,
                    "suggestion": item.suggestion,
                    "expected_gain": item.expected_gain,
                    "risk": item.risk,
                    "status": item.status,
                    "context": item.context,
                    "created_at": item.created_at.isoformat(),
                }
                for item in suggestions
            ],
            "logs": [
                {
                    "id": str(item.id),
                    "component": item.component,
                    "version_from": item.version_from,
                    "version_to": item.version_to,
                    "change": item.change,
                    "outcome": item.outcome,
                    "created_at": item.created_at.isoformat(),
                }
                for item in logs
            ],
            "outcomes": [
                {
                    "id": str(item.id),
                    "action": item.action,
                    "context": item.context,
                    "outcome": item.outcome,
                    "created_at": item.created_at.isoformat(),
                }
                for item in outcomes
            ],
            "guardrails": list(IMMUTABLE_RULES.keys()),
        }

    def approve_suggestion(self, suggestion_id: uuid.UUID, actor: str | None, note: str | None) -> dict | None:
        suggestion = self.db.query(EvolutionPolicySuggestion).filter(EvolutionPolicySuggestion.id == suggestion_id).first()
        if suggestion is None:
            return None
        suggestion.status = "approved"
        suggestion.decided_by = actor
        suggestion.decision_note = note
        suggestion.decided_at = datetime.now(timezone.utc)
        self.db.add(suggestion)
        self.db.commit()
        self.db.refresh(suggestion)

        strategy = (suggestion.context or {}).get("strategy", {})
        target_version = str(strategy.get("version") or "v1")
        component = suggestion.component or "autonomy"
        state = self._current_state()
        version_from = state.version
        state.version = target_version
        state.enabled = True
        state.updated_at = datetime.now(timezone.utc)
        state.note = note or suggestion.suggestion
        self.db.add(state)

        strategy_code = str(strategy.get("strategy_code") or "")
        if strategy_code:
            snapshot = (
                self.db.query(EvolutionStrategySnapshot)
                .filter(
                    EvolutionStrategySnapshot.component == component,
                    EvolutionStrategySnapshot.strategy_code == strategy_code,
                )
                .order_by(EvolutionStrategySnapshot.created_at.desc())
                .first()
            )
            if snapshot is not None:
                snapshot.status = "active"
                self.db.add(snapshot)

        self._record_log(
            component=component,
            version_from=version_from,
            version_to=target_version,
            change={
                "suggestion_id": str(suggestion.id),
                "suggestion_code": suggestion.suggestion_code,
                "strategy": strategy,
                "decision": "approved",
            },
            outcome=suggestion.context.get("validation", {}),
        )

        return {"id": str(suggestion.id), "status": suggestion.status}

    def reject_suggestion(self, suggestion_id: uuid.UUID, actor: str | None, note: str | None) -> dict | None:
        suggestion = self.db.query(EvolutionPolicySuggestion).filter(EvolutionPolicySuggestion.id == suggestion_id).first()
        if suggestion is None:
            return None
        suggestion.status = "rejected"
        suggestion.decided_by = actor
        suggestion.decision_note = note
        suggestion.decided_at = datetime.now(timezone.utc)
        self.db.add(suggestion)
        self.db.commit()
        self.db.refresh(suggestion)
        return {"id": str(suggestion.id), "status": suggestion.status}

    def kill_switch(self) -> dict:
        overview = self.list_overview()
        metrics = overview["strategies"][0]["metrics"] if overview["strategies"] else {}
        state = kill_switch(metrics=metrics, autonomy_enabled=True)
        return state

    def run(self, *, scenario_code: str = "degradation", steps: int = 30, chaos_intensity: float = 0.5, exploration_rate: float = 0.1) -> dict:
        return self.evaluate_strategies(
            scenario_code=scenario_code,
            steps=steps,
            chaos_intensity=chaos_intensity,
            exploration_rate=exploration_rate,
        )
