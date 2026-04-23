from __future__ import annotations

from datetime import datetime, timezone
import uuid

from sqlalchemy.orm import Session

from app.core.config import settings
from app.ai.hybrid.pipeline import build_hybrid_reasoning
from app.gnn import build_graph_sample, predict_action
from app.models.predictive_run import PredictiveRun
from app.prediction.anomaly import build_prediction_anomaly_summary
from app.prediction.insight import build_predictive_insight
from app.prediction import run_prediction_pipeline
from app.repositories.predictive_run_repository import PredictiveRunRepository
from app.runtime.partitioning.partition_strategy import build_partition
from app.runtime.queues.base_queue import BaseQueue
from app.runtime.events.emitter import emit_runtime_event
from app.services.incident_detail_service import IncidentDetailService
from app.services.topology_intelligence_service import TopologyIntelligenceService
from app.services.topology_service import TopologyService
from app.simulation.service import SimulationService


def _float_from(value: object, default: float = 0.0) -> float:
    if isinstance(value, dict):
        for key in ("forecast", "value", "score", "confidence", "mean", "peak", "current_entropy", "entropy"):
            nested = value.get(key)
            if isinstance(nested, (int, float, str)) and not isinstance(nested, bool):
                try:
                    return float(nested)
                except (TypeError, ValueError):
                    continue
        return default
    try:
        if value is None:
            return default
        return float(value)
    except (TypeError, ValueError):
        return default


def _normalize_predictive_insight(predictive_insight: dict) -> dict:
    if not isinstance(predictive_insight, dict):
        return {}
    normalized = dict(predictive_insight)
    entropy_detail = normalized.get("entropy_forecast")
    if isinstance(entropy_detail, dict):
        normalized["entropy_forecast_detail"] = entropy_detail
        normalized["entropy_forecast"] = _float_from(
            normalized.get("entropy_forecast_value")
            or entropy_detail.get("forecast")
            or entropy_detail.get("value")
            or entropy_detail.get("current_entropy")
            or entropy_detail.get("entropy")
        )
    else:
        normalized["entropy_forecast"] = _float_from(entropy_detail)
    normalized.pop("entropy_forecast_value", None)
    return normalized


class PredictiveService:
    def __init__(self, db: Session, tenant_id: str | None = None) -> None:
        self.db = db
        self.tenant_id = tenant_id or "default"
        self.repo = PredictiveRunRepository(db)
        self.incident_detail = IncidentDetailService(db)
        self.topology = TopologyService(db)
        self.topology_intelligence = TopologyIntelligenceService(db)
        self.simulation = SimulationService(db, tenant_id=self.tenant_id)

    def _scenario_title(self, scenario_code: str) -> str:
        return {
            "cascade_failure": "Cascade Failure",
            "silent_degradation": "Silent Degradation",
            "false_positive_storm": "False-Positive Storm",
            "custom_scenario": "Natural Language Scenario",
        }.get(scenario_code, "Custom Scenario")

    def _resolve_scenario(self, scenario_code: str, scenario_description: str | None) -> tuple[str, str | None]:
        description = (scenario_description or "").strip()
        if not description:
            return scenario_code, None

        lowered = description.lower()
        if any(keyword in lowered for keyword in ("cascade", "blast radius", "propagation")):
            return "cascade_failure", description
        if any(keyword in lowered for keyword in ("degradation", "drift", "latency", "slow")):
            return "silent_degradation", description
        if any(keyword in lowered for keyword in ("false positive", "alert storm", "noise", "noisy")):
            return "false_positive_storm", description
        return "custom_scenario", description

    def _forecast_points(self, *, base_value: float, steps: int, scenario_code: str, chaos_intensity: float) -> list[dict]:
        drift = {
            "cascade_failure": 1.35,
            "silent_degradation": 1.08,
            "false_positive_storm": 0.92,
        }.get(scenario_code, 1.0)
        points: list[dict] = []
        current = base_value
        for index in range(steps):
            growth = drift + (chaos_intensity * 0.8) + (index * 0.05)
            current = min(100.0, round(current * growth * 0.22 + current * 0.78, 2))
            lower = round(max(0.0, current - (4.0 + chaos_intensity * 6.0)), 2)
            upper = round(min(100.0, current + (4.0 + chaos_intensity * 7.0)), 2)
            confidence = round(max(0.45, min(0.95, 0.88 - (index * 0.03) - (chaos_intensity * 0.08))), 2)
            points.append(
                {
                    "step": index + 1,
                    "value": current,
                    "lower": lower,
                    "upper": upper,
                    "confidence": confidence,
                }
            )
        return points

    def _ranked_candidates(self, *, context: dict, topology: dict, scenario_code: str) -> list[dict]:
        cmdb_ci = context.get("cmdb_ci") or "unknown"
        service = context.get("business_service") or cmdb_ci
        base_pressure = float(topology.get("system_chaos", 0.0)) + float(context.get("priority") or 0) / 5.0
        candidates = [
            {
                "scenario_code": scenario_code,
                "title": self._scenario_title(scenario_code),
                "recommended_action": f"Investigate root cause on {cmdb_ci}",
                "expected_impact": "Reduces propagation into dependent systems",
                "risk": "medium" if base_pressure >= 1.2 else "low",
                "confidence": round(min(0.96, 0.72 + (base_pressure * 0.1)), 2),
                "score": round(min(1.0, 0.55 + base_pressure * 0.18), 4),
            },
            {
                "scenario_code": "simulation_validation",
                "title": "Simulation Validation",
                "recommended_action": "Simulate fix order before approval",
                "expected_impact": "Improves decision certainty and reduces operator risk",
                "risk": "low",
                "confidence": round(min(0.94, 0.78 + (base_pressure * 0.05)), 2),
                "score": round(min(1.0, 0.62 + base_pressure * 0.08), 4),
            },
            {
                "scenario_code": "capacity_guardrail",
                "title": "Capacity Guardrail",
                "recommended_action": f"Scale service guardrails around {service}",
                "expected_impact": "Limits the blast radius of downstream pressure",
                "risk": "medium" if base_pressure >= 1.0 else "low",
                "confidence": round(min(0.93, 0.69 + (base_pressure * 0.07)), 2),
                "score": round(min(1.0, 0.48 + base_pressure * 0.14), 4),
            },
        ]
        candidates.sort(key=lambda item: item["score"], reverse=True)
        return candidates

    def _shadow_ai_plan(self, *, incident_id: str, scenario_code: str, topology: dict) -> dict:
        graph_topology = topology
        graph_sample = build_graph_sample(
            [
                {
                    "node_id": node,
                    "kind": node.split(":", 1)[0] if ":" in node else "node",
                    "features": {
                        "base_chaos": float(graph_topology.get("base_chaos", {}).get(node, 0.0) or 0.0),
                        "effective_chaos": float(graph_topology.get("effective_chaos", {}).get(node, 0.0) or 0.0),
                    },
                }
                for node in graph_topology.get("base_chaos", {})
            ],
            [
                {
                    "source": source,
                    "target": target,
                    "weight": float(graph_topology.get("effective_chaos", {}).get(source, 0.5) or 0.5),
                }
                for source, targets in graph_topology.get("graph", {}).items()
                for target in targets
            ],
            anchor_incident_id=incident_id,
            scenario=scenario_code,
        )
        return predict_action(graph_sample)

    def _shadow_hybrid_reasoning(
        self,
        *,
        incident_detail: dict,
        context: dict,
        topology: dict,
        forecast: dict,
        anomaly_summary: dict,
        advisory: dict,
        shadow_ai_plan: dict,
    ) -> dict:
        return build_hybrid_reasoning(
            incident_detail=incident_detail,
            context=context,
            topology=topology,
            forecast=forecast,
            anomaly_summary=anomaly_summary,
            advisory=advisory,
            shadow_ai_plan=shadow_ai_plan,
        )

    def _persist_predictive_insight(
        self,
        *,
        incident_detail: dict,
        scenario_code: str,
        predictive_insight: dict,
        context: dict,
        simulation: dict,
        predictive_run_id: str | None = None,
    ) -> dict:
        from app.models.predictive_insight import PredictiveInsight

        predictive_insight = _normalize_predictive_insight(predictive_insight)

        row = PredictiveInsight(
            tenant_id=self.tenant_id,
            incident_id=str(incident_detail["sys_id"]),
            scenario_code=scenario_code,
            risk_score=_float_from(predictive_insight.get("risk_score", 0.0)),
            chaos_score=_float_from(predictive_insight.get("chaos_score", 0.0)),
            predicted_load=_float_from(predictive_insight.get("predicted_load", 0.0)),
            entropy_current=_float_from(predictive_insight.get("entropy_current", 0.0)),
            entropy_forecast=_float_from(predictive_insight.get("entropy_forecast", 0.0)),
            classification=str(predictive_insight.get("classification") or "low"),
            proactive_action=str((predictive_insight.get("proactive_advisory") or {}).get("proactive_action") or "monitor"),
            advisory_only=bool((predictive_insight.get("proactive_advisory") or {}).get("advisory_only", True)),
            signals=list(predictive_insight.get("signals") or []),
            details={
                "scenario_code": scenario_code,
                "context": context,
                "simulation_metrics": simulation.get("metrics", {}),
                "lstm_prediction": predictive_insight.get("lstm_prediction", {}),
                "entropy_forecast_detail": predictive_insight.get("entropy_forecast", {}),
                "pre_incident_detection": predictive_insight.get("pre_incident_detection", {}),
                "chaos_signal": predictive_insight.get("chaos_signal", {}),
                "proactive_advisory": predictive_insight.get("proactive_advisory", {}),
            },
        )
        self.db.add(row)
        self.db.commit()
        self.db.refresh(row)
        try:
            emit_runtime_event(
                self.db,
                event_type="PredictiveInsightReady",
                environment=str(context.get("environment") or "dev"),
                anchors={
                    "analysis_id": predictive_run_id or str(incident_detail["sys_id"]),
                    "job_id": predictive_run_id or str(incident_detail["sys_id"]),
                    "incident_id": str(incident_detail["sys_id"]),
                    "scenario_id": scenario_code,
                    "workspace_id": predictive_run_id or str(incident_detail["sys_id"]),
                    "correlation_id": str(context.get("correlation_id") or incident_detail.get("correlation_id") or incident_detail["sys_id"]),
                },
                status="success",
                metadata={
                    "tenant_id": self.tenant_id,
                    "scenario_code": scenario_code,
                    "classification": predictive_insight.get("classification"),
                    "proactive_action": (predictive_insight.get("proactive_advisory") or {}).get("proactive_action"),
                },
                data={
                    "predictive_insight": predictive_insight,
                    "simulation_metrics": simulation.get("metrics", {}),
                },
            )
        except Exception:
            pass
        return predictive_insight

    def _build_result_payload(
        self,
        *,
        incident_detail: dict,
        context: dict,
        topology: dict,
        simulation: dict,
        scenario_code: str,
        steps: int,
        chaos_intensity: float,
        scenario_description: str | None = None,
    ) -> dict:
        base_pressure = float(topology.get("system_chaos", 0.0)) * 25.0
        base_pressure += float(context.get("priority") or 0) * 8.0
        base_pressure += float(len(context.get("related_servers", []))) * 5.0
        base_pressure += float(len(context.get("related_applications", []))) * 3.0
        base_pressure = min(100.0, max(5.0, base_pressure))

        baseline_points = self._forecast_points(
            base_value=base_pressure,
            steps=max(3, min(12, steps)),
            scenario_code="baseline",
            chaos_intensity=max(0.0, chaos_intensity * 0.35),
        )
        forecast_points = self._forecast_points(
            base_value=base_pressure,
            steps=max(3, min(12, steps)),
            scenario_code=scenario_code,
            chaos_intensity=chaos_intensity,
        )
        baseline_values = [point["value"] for point in baseline_points]
        forecast_values = [point["value"] for point in forecast_points]
        trend = "increasing" if forecast_values[-1] >= forecast_values[0] else "decreasing"
        baseline_trend = "increasing" if baseline_values[-1] >= baseline_values[0] else "decreasing"
        peak = max(forecast_values)
        baseline_peak = max(baseline_values)
        mean = round(sum(forecast_values) / len(forecast_values), 2)
        baseline_mean = round(sum(baseline_values) / len(baseline_values), 2)
        confidence = round(max(0.5, min(0.95, 0.84 - (chaos_intensity * 0.12) + (len(context.get("related_events", [])) * 0.01))), 2)
        baseline_confidence = round(max(0.5, min(0.95, confidence + 0.03)), 2)

        prediction_models = run_prediction_pipeline(
            incident_detail=incident_detail,
            context=context,
            topology=topology,
            simulation=simulation,
            steps=steps,
        )
        model_breakdown = {
            "feature_vector": prediction_models["feature_vector"],
            "markov": {
                "family": prediction_models["markov"]["family"],
                "version": prediction_models["markov"]["version"],
                "summary": prediction_models["markov"]["explanation"],
                "confidence": round(max(0.0, min(1.0, 1.0 - float(prediction_models["markov"]["failure_probability_next_24h"]))), 4),
                "score": float(prediction_models["markov"]["failure_probability_next_24h"]),
                "state": prediction_models["markov"]["likely_state"],
                "output": prediction_models["markov"],
            },
            "monte_carlo": {
                "family": prediction_models["monte_carlo"]["family"],
                "version": prediction_models["monte_carlo"]["version"],
                "summary": prediction_models["monte_carlo"]["explanation"],
                "confidence": round(max(0.0, min(1.0, 1.0 - float(prediction_models["monte_carlo"]["variance"]))), 4),
                "score": float(prediction_models["monte_carlo"]["failure_probability"]),
                "state": "sampled",
                "output": prediction_models["monte_carlo"],
            },
            "lstm": {
                "family": prediction_models["lstm"]["family"],
                "version": prediction_models["lstm"]["version"],
                "summary": prediction_models["lstm"]["explanation"],
                "confidence": float(prediction_models["lstm"]["confidence"]),
                "score": float(prediction_models["lstm"]["sequence_score"]),
                "state": prediction_models["lstm"]["trend"],
                "output": prediction_models["lstm"],
            },
            "chaos": {
                "family": prediction_models["chaos"]["family"],
                "version": prediction_models["chaos"]["version"],
                "summary": prediction_models["chaos"]["explanation"],
                "confidence": round(max(0.0, min(1.0, 1.0 - abs(float(prediction_models["chaos"]["lyapunov_exponent"])))), 4),
                "score": float(prediction_models["chaos"]["chaos_score"]),
                "state": prediction_models["chaos"]["classification"],
                "output": prediction_models["chaos"],
            },
            "evaluation": prediction_models["evaluation"],
            "coverage": prediction_models["coverage"],
        }
        model_confidence = float(prediction_models["evaluation"]["consensus"])
        confidence = round(max(confidence, min(0.98, model_confidence)), 2)
        baseline_confidence = round(max(0.5, min(0.95, max(baseline_confidence, model_confidence))), 2)

        ranked_scenarios = self._ranked_candidates(
            context={**incident_detail, **context},
            topology=topology,
            scenario_code=scenario_code,
        )
        top_candidate = ranked_scenarios[0]
        anomaly_summary = build_prediction_anomaly_summary(
            forecast={
                "points": forecast_points,
                "trend": trend,
                "peak": round(peak, 2),
                "mean": mean,
                "confidence": confidence,
            },
            ranked_scenarios=ranked_scenarios,
        )
        shadow_ai_plan = self._shadow_ai_plan(
            incident_id=str(incident_detail["sys_id"]),
            scenario_code=scenario_code,
            topology=topology,
        )
        predictive_insight = build_predictive_insight(
            prediction_models=prediction_models,
            simulation=simulation,
            context=context,
            scenario_code=scenario_code,
            steps=steps,
        )
        advisory = {
            "root_incident": str(incident_detail["sys_id"]),
            "recommended_action": top_candidate["recommended_action"],
            "expected_impact": top_candidate["expected_impact"],
            "risk": top_candidate["risk"],
            "priority_order": [
                str(incident_detail["number"]),
                str(incident_detail.get("parent_incident") or incident_detail["number"]),
                top_candidate["scenario_code"],
            ],
        }

        return {
            "baseline_forecast": {
                "trend": baseline_trend,
                "peak": round(baseline_peak, 2),
                "mean": baseline_mean,
                "confidence": baseline_confidence,
                "points": baseline_points,
            },
            "forecast": {
                "trend": trend,
                "peak": round(peak, 2),
                "mean": mean,
                "confidence": confidence,
                "points": forecast_points,
            },
            "model_breakdown": model_breakdown,
            "ranked_scenarios": ranked_scenarios,
            "simulation": simulation,
            "advisory": advisory,
            "anomaly_summary": anomaly_summary,
            "shadow_ai_plan": shadow_ai_plan,
            "predictive_insight": predictive_insight,
            "hybrid_reasoning": self._shadow_hybrid_reasoning(
                incident_detail=incident_detail,
                context=context,
                topology=topology,
                forecast={
                    "trend": trend,
                    "peak": round(peak, 2),
                    "mean": mean,
                    "confidence": confidence,
                },
                anomaly_summary=anomaly_summary,
                advisory=advisory,
                shadow_ai_plan=shadow_ai_plan,
            ),
            "topology_intelligence": topology.get("topology_intelligence", topology),
            "comparison": {
                "peak_delta": round(peak - baseline_peak, 2),
                "mean_delta": round(mean - baseline_mean, 2),
                "confidence_delta": round(confidence - baseline_confidence, 2),
                "baseline_trend": baseline_trend,
                "scenario_trend": trend,
            },
            "scenario_description": scenario_description,
        }

    def _row_to_dict(self, row: PredictiveRun) -> dict:
        scenario_description = None
        if isinstance(row.execution_context, dict):
            scenario_description = row.execution_context.get("scenario_description")
        predictive_insight = _normalize_predictive_insight(dict(row.predictive_insight or {}))
        if not predictive_insight:
            anomaly_prediction = (row.anomaly_summary or {}).get("prediction", {})
            anomaly_swarm = (row.anomaly_summary or {}).get("swarm", {})
            predictive_insight = {
                "scenario_code": row.scenario_code,
                "risk_score": round(float(anomaly_prediction.get("score", 0.0) or 0.0), 4),
                "chaos_score": round(float(anomaly_swarm.get("anomaly_score", 0.0) or 0.0), 4),
                "predicted_load": round(float((row.forecast or {}).get("mean", 0.0) or 0.0) / 100.0, 4),
                "entropy_current": round(float(anomaly_prediction.get("score", 0.0) or 0.0), 4),
                "entropy_forecast": round(float((row.forecast or {}).get("peak", 0.0) or 0.0) / 100.0, 4),
                "classification": str((row.anomaly_summary or {}).get("risk_level") or "low"),
                "proactive_action": str((row.advisory or {}).get("recommended_action") or "monitor"),
                "advisory_only": bool((row.anomaly_summary or {}).get("advisory_only", True)),
                "signals": list((row.anomaly_summary or {}).get("signals") or []),
                "details": {},
            }
        predictive_insight.setdefault("proactive_action", str((row.advisory or {}).get("recommended_action") or "monitor"))
        predictive_insight.setdefault("advisory_only", bool((row.anomaly_summary or {}).get("advisory_only", True)))
        predictive_insight.setdefault("details", {})
        return {
            "id": str(row.id),
            "tenant_id": row.tenant_id,
            "incident_id": row.incident_id,
            "scenario_code": row.scenario_code,
            "steps": row.steps,
            "chaos_intensity": row.chaos_intensity,
            "scenario_description": scenario_description,
            "status": row.status,
            "error_message": row.error_message,
            "started_at": row.started_at.isoformat() if row.started_at else None,
            "finished_at": row.finished_at.isoformat() if row.finished_at else None,
            "execution_context": row.execution_context,
            "baseline_forecast": row.baseline_forecast,
            "forecast": row.forecast,
            "model_breakdown": row.model_breakdown,
            "comparison": row.comparison,
            "ranked_scenarios": row.ranked_scenarios,
            "simulation": row.simulation,
            "advisory": row.advisory,
            "anomaly_summary": row.anomaly_summary,
            "shadow_ai_plan": row.shadow_ai_plan,
            "predictive_insight": predictive_insight,
            "hybrid_reasoning": row.hybrid_reasoning,
            "topology_intelligence": row.topology_intelligence,
            "created_at": row.created_at.isoformat(),
        }

    def run(
        self,
        *,
        incident_id: uuid.UUID,
        scenario_code: str,
        steps: int,
        chaos_intensity: float,
        scenario_description: str | None = None,
    ) -> dict:
        resolved_scenario_code, resolved_description = self._resolve_scenario(scenario_code, scenario_description)
        incident_detail = self.incident_detail.get_incident_detail(incident_id, tenant_id=self.tenant_id)
        topology = self.topology_intelligence.learn()
        simulation = self.simulation.run(
            scenario_code=resolved_scenario_code,
            steps=steps,
            chaos_intensity=chaos_intensity,
        )
        context = incident_detail.get("execution_context", {})
        if resolved_description:
            context = {**context, "scenario_description": resolved_description}
        result_payload = self._build_result_payload(
            incident_detail=incident_detail,
            context=context,
            topology=topology,
            simulation=simulation,
            scenario_code=resolved_scenario_code,
            steps=steps,
            chaos_intensity=chaos_intensity,
            scenario_description=resolved_description,
        )
        now = datetime.now(timezone.utc)
        row = PredictiveRun(
            tenant_id=self.tenant_id,
            incident_id=str(incident_detail["sys_id"]),
            scenario_code=resolved_scenario_code,
            steps=max(3, min(12, steps)),
            chaos_intensity=chaos_intensity,
            status="completed",
            error_message=None,
            started_at=now,
            finished_at=now,
            execution_context=context,
            baseline_forecast=result_payload["baseline_forecast"],
            forecast=result_payload["forecast"],
            model_breakdown=result_payload["model_breakdown"],
            comparison=result_payload["comparison"],
            ranked_scenarios=result_payload["ranked_scenarios"],
            simulation=result_payload["simulation"],
            advisory=result_payload["advisory"],
            anomaly_summary=result_payload["anomaly_summary"],
            shadow_ai_plan=result_payload["shadow_ai_plan"],
            predictive_insight=_normalize_predictive_insight(result_payload["predictive_insight"]),
            hybrid_reasoning=result_payload["hybrid_reasoning"],
            topology_intelligence=result_payload["topology_intelligence"],
        )
        persisted = self.repo.create(row)
        self._persist_predictive_insight(
            incident_detail=incident_detail,
            scenario_code=resolved_scenario_code,
            predictive_insight=_normalize_predictive_insight(result_payload["predictive_insight"]),
            context=context,
            simulation=simulation,
            predictive_run_id=str(persisted.id),
        )
        payload = {
            "tenant_id": self.tenant_id,
            "incident_id": str(incident_detail["sys_id"]),
            "scenario_code": resolved_scenario_code,
            "steps": max(3, min(12, steps)),
            "chaos_intensity": chaos_intensity,
            "scenario_description": resolved_description,
            "status": "completed",
            "error_message": None,
            "started_at": now.isoformat(),
            "finished_at": now.isoformat(),
            "execution_context": context,
            **result_payload,
            "created_at": now.isoformat(),
            "id": str(persisted.id),
        }
        return payload

    def queue_run(
        self,
        *,
        incident_id: uuid.UUID,
        scenario_code: str,
        steps: int,
        chaos_intensity: float,
        scenario_description: str | None = None,
    ) -> dict:
        resolved_scenario_code, resolved_description = self._resolve_scenario(scenario_code, scenario_description)
        run_id = uuid.uuid4()
        row = PredictiveRun(
            id=run_id,
            tenant_id=self.tenant_id,
            incident_id=str(incident_id),
            scenario_code=resolved_scenario_code,
            steps=max(3, min(12, steps)),
            chaos_intensity=chaos_intensity,
            status="queued",
            execution_context={"scenario_description": resolved_description} if resolved_description else {},
            baseline_forecast={},
            forecast={},
            model_breakdown={},
            comparison={},
            ranked_scenarios=[],
            simulation={},
            advisory={},
            anomaly_summary={},
            shadow_ai_plan={},
            hybrid_reasoning={},
            topology_intelligence={},
        )
        self.repo.create(row)
        queue = BaseQueue(self.db)
        queue.enqueue(
            job_type="predictive",
            payload={
                "predictive_run_id": str(run_id),
                "incident_id": str(incident_id),
                "scenario_code": resolved_scenario_code,
                "steps": max(3, min(12, steps)),
                "chaos_intensity": chaos_intensity,
                "scenario_description": resolved_description,
                "anchors": {
                    "analysis_id": str(run_id),
                    "job_id": str(run_id),
                    "incident_id": str(incident_id),
                    "scenario_id": resolved_scenario_code,
                    "workspace_id": str(incident_id),
                    "correlation_id": str(incident_id),
                },
            },
            partition_key=build_partition(settings.APP_ENV, "predictive", 2),
            environment=settings.APP_ENV,
            tenant_id=self.tenant_id,
            job_id=run_id,
            anchors={
                "analysis_id": str(run_id),
                "job_id": str(run_id),
                "incident_id": str(incident_id),
                "scenario_id": resolved_scenario_code,
                "workspace_id": str(incident_id),
                "correlation_id": str(incident_id),
            },
            priority=2,
        )
        persisted = self.repo.get_by_id(run_id, tenant_id=self.tenant_id)
        if persisted is None:
            raise ValueError("Predictive run could not be queued")
        return {
            "job_id": str(run_id),
            "predictive_run_id": str(run_id),
            "status": persisted.status,
            "incident_id": persisted.incident_id,
            "scenario_code": persisted.scenario_code,
            "steps": persisted.steps,
            "chaos_intensity": persisted.chaos_intensity,
            "scenario_description": resolved_description,
            "retry_count": 0,
            "error_message": None,
            "created_at": persisted.created_at.isoformat(),
            "queued_at": None,
            "started_at": None,
            "finished_at": None,
        }

    def complete_run(self, run_id: uuid.UUID) -> dict:
        row = self.repo.get_by_id(run_id, tenant_id=self.tenant_id)
        if row is None:
            raise ValueError("Predictive run not found")
        if row.status == "completed":
            return self._row_to_dict(row)

        now = datetime.now(timezone.utc)
        row.status = "running"
        row.started_at = row.started_at or now
        self.db.commit()
        try:
            incident_detail = self.incident_detail.get_incident_detail(uuid.UUID(row.incident_id), tenant_id=self.tenant_id)
            topology = self.topology_intelligence.learn()
            simulation = self.simulation.run(
                scenario_code=row.scenario_code,
                steps=row.steps,
                chaos_intensity=row.chaos_intensity,
            )
            context = incident_detail.get("execution_context", {})
            scenario_description = None
            if isinstance(row.execution_context, dict):
                scenario_description = row.execution_context.get("scenario_description")
            if scenario_description:
                context = {**context, "scenario_description": scenario_description}
            result_payload = self._build_result_payload(
                incident_detail=incident_detail,
                context=context,
                topology=topology,
                simulation=simulation,
                scenario_code=row.scenario_code,
                steps=row.steps,
                chaos_intensity=row.chaos_intensity,
                scenario_description=scenario_description,
            )
            row.execution_context = context
            row.baseline_forecast = result_payload["baseline_forecast"]
            row.forecast = result_payload["forecast"]
            row.model_breakdown = result_payload["model_breakdown"]
            row.comparison = result_payload["comparison"]
            row.ranked_scenarios = result_payload["ranked_scenarios"]
            row.simulation = result_payload["simulation"]
            row.advisory = result_payload["advisory"]
            row.anomaly_summary = result_payload["anomaly_summary"]
            row.shadow_ai_plan = result_payload["shadow_ai_plan"]
            row.predictive_insight = _normalize_predictive_insight(result_payload["predictive_insight"])
            row.hybrid_reasoning = result_payload["hybrid_reasoning"]
            row.topology_intelligence = result_payload["topology_intelligence"]
            row.status = "completed"
            row.error_message = None
            row.finished_at = datetime.now(timezone.utc)
            self.db.commit()
            self._persist_predictive_insight(
                incident_detail=incident_detail,
                scenario_code=row.scenario_code,
                predictive_insight=_normalize_predictive_insight(result_payload["predictive_insight"]),
                context=context,
                simulation=simulation,
                predictive_run_id=str(row.id),
            )
            return self._row_to_dict(row)
        except Exception as exc:
            row.status = "failed"
            row.error_message = str(exc)
            row.finished_at = datetime.now(timezone.utc)
            self.db.commit()
            raise

    def list_runs(self, *, incident_id: str | None = None, limit: int = 20, offset: int = 0) -> list[dict]:
        rows = self.repo.list_runs(tenant_id=self.tenant_id, incident_id=incident_id, status="completed", limit=limit, offset=offset)
        return [self._row_to_dict(row) for row in rows]

    def get_run(self, run_id: uuid.UUID) -> dict | None:
        row = self.repo.get_by_id(run_id, tenant_id=self.tenant_id)
        if row is None or row.status != "completed":
            return None
        return self._row_to_dict(row)

    def get_job_status(self, job_id: uuid.UUID) -> dict | None:
        job = BaseQueue(self.db).get_job(job_id)
        row = self.repo.get_by_id(job_id, tenant_id=self.tenant_id)
        if job is None and row is None:
            return None
        payload = job.get("payload") if job else {}
        return {
            "job_id": str(job_id),
            "predictive_run_id": str(job_id),
            "status": row.status if row is not None else job["status"] if job else "not_found",
            "incident_id": row.incident_id if row is not None else str(payload.get("incident_id") or ""),
            "scenario_code": row.scenario_code if row is not None else str(payload.get("scenario_code") or ""),
            "steps": row.steps if row is not None else int(payload.get("steps") or 0),
            "chaos_intensity": row.chaos_intensity if row is not None else float(payload.get("chaos_intensity") or 0.0),
            "scenario_description": (
                row.execution_context.get("scenario_description") if row is not None and isinstance(row.execution_context, dict) else payload.get("scenario_description")
            ),
            "retry_count": int(job["retry_count"]) if job else 0,
            "error_message": row.error_message if row is not None else (job["error_message"] if job else None),
            "created_at": row.created_at.isoformat() if row is not None else (job["created_at"].isoformat() if job and job["created_at"] else None),
            "queued_at": job["queued_at"].isoformat() if job and job.get("queued_at") else None,
            "started_at": row.started_at.isoformat() if row is not None and row.started_at else (job["started_at"].isoformat() if job and job.get("started_at") else None),
            "finished_at": row.finished_at.isoformat() if row is not None and row.finished_at else (job["finished_at"].isoformat() if job and job.get("finished_at") else None),
        }

    def get_latest_run_for_incident(self, incident_id: str) -> dict | None:
        rows = self.repo.list_runs(tenant_id=self.tenant_id, incident_id=incident_id, status="completed", limit=1, offset=0)
        if not rows:
            return None
        return self._row_to_dict(rows[0])
