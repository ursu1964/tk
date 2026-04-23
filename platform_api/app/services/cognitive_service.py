from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any, Callable

from sqlalchemy.orm import Session

from app.ai.hybrid.pipeline import build_hybrid_reasoning
from app.ai.memory.retriever import build_memory_query_text, build_query_embedding_from_text, build_topic_key, retrieve_similar_memories
from app.ai.orchestration.orchestrator import orchestrate
from app.ai.pipeline import plan_pipeline
from app.ai.rl.model import RLModel
from app.ai.swarm.agents.failover_agent import FailoverAgent
from app.ai.swarm.agents.restart_agent import RestartAgent
from app.ai.swarm.agents.scale_agent import ScaleAgent
from app.ai.swarm.swarm_runner import run_swarm
from app.gnn import FusionPolicy, build_graph_sample, predict_action, predict_root_cause
from app.simulation.engine.simulation_runner import run_simulation
from app.simulation.engine.simulation_runner import build_default_state


MemorySink = Callable[[str, dict[str, Any]], None]
RetrainFn = Callable[[list[float]], dict[str, Any]]


class CognitiveService:
    def __init__(self, db: Session | None = None, tenant_id: str = "default") -> None:
        self.db = db
        self.tenant_id = tenant_id

    def _store_memory(self, context_type: str, data: dict[str, Any]) -> dict[str, Any]:
        record = {"context_type": context_type, "data": data}
        if self.db is None:
            return record
        from app.models.agent_memory import AgentMemory

        incident_id = str(data.get("incident_id") or "")
        topic_key = str(data.get("topic_key") or "")
        action_value = data.get("action")
        if isinstance(action_value, dict):
            action_value = action_value.get("action") or action_value.get("label") or action_value.get("type")
        action_text = str(action_value or "")
        result_status = str(data.get("result_status") or data.get("result") or data.get("status") or "shadow")
        topic_key = str(
            data.get("topic_key")
            or build_topic_key(
                incident_id,
                action_text,
                result_status,
                data.get("memory_query"),
                data.get("root_cause"),
                data.get("summary"),
            )
        )
        success = data.get("success")
        if success is None:
            success = bool(
                data.get("result", {}).get("shadow", {}).get("status") == "simulated"
                if isinstance(data.get("result"), dict)
                else False
            )
        summary = str(data.get("summary") or f"{incident_id or 'unknown'} {action_text or 'action'} {result_status}")
        row = AgentMemory(
            context_type=context_type,
            incident_id=incident_id or None,
            topic_key=topic_key or None,
            action=action_text or None,
            result_status=result_status or None,
            success=bool(success),
            summary=summary[:500],
            data=data,
        )
        self.db.add(row)
        self.db.commit()
        self.db.refresh(row)
        record["id"] = str(row.id)
        record["created_at"] = row.created_at.isoformat()
        return record

    def _build_topology(self, nodes: list[dict], edges: list[dict]) -> dict[str, Any]:
        graph = {}
        base_chaos: dict[str, float] = {}
        effective_chaos: dict[str, float] = {}
        for node in nodes:
            node_id = str(node["node_id"])
            features = {k: float(v) for k, v in (node.get("features") or {}).items() if isinstance(v, (int, float))}
            chaos = float(features.get("chaos", features.get("effective_chaos", 0.0)) or 0.0)
            graph.setdefault(node_id, [])
            base_chaos[node_id] = round(min(1.0, chaos), 4)
            effective_chaos[node_id] = round(min(1.0, chaos * 1.1), 4)
        for edge in edges:
            source = str(edge["source"])
            target = str(edge["target"])
            graph.setdefault(source, [])
            graph.setdefault(target, [])
            graph[source].append(target)
        for node_id in graph:
            if node_id not in base_chaos:
                base_chaos[node_id] = 0.0
            if node_id not in effective_chaos:
                effective_chaos[node_id] = 0.0
        system_chaos = max(effective_chaos.values()) if effective_chaos else 0.0
        return {
            "node_count": len(graph),
            "edge_count": sum(len(targets) for targets in graph.values()),
            "graph": graph,
            "base_chaos": base_chaos,
            "effective_chaos": effective_chaos,
            "system_chaos": round(system_chaos, 4),
        }

    def _retrain(self, series: list[float]) -> dict[str, Any]:
        if not series:
            return {"status": "skipped", "reason": "no_series"}
        if self.db is None:
            return {"status": "skipped", "reason": "no_database"}
        from app.mlops.training.training_runner import train_model

        result = train_model(
            self.db,
            model_name="cognitive_pressure",
            series=series,
            feature_definition="incident pressure series for cognitive retraining",
            environment="local",
        )
        return {"status": "trained", "result": result}

    def run(self, payload: dict[str, Any], *, retrain_fn: RetrainFn | None = None, memory_sink: MemorySink | None = None) -> dict[str, Any]:
        incident_detail = dict(payload.get("incident_detail") or {})
        incident_id = str(payload.get("incident_id") or incident_detail.get("sys_id") or uuid.uuid4())
        context = dict(payload.get("context") or {})
        context.setdefault("incident_id", incident_id)
        context.setdefault("priority", incident_detail.get("priority", context.get("priority", 3)))
        context.setdefault("chaos_score", incident_detail.get("chaos_score", context.get("chaos_score", 0.0)))
        context.setdefault("risk", "high" if float(context.get("chaos_score", 0.0) or 0.0) >= 0.75 else "low")
        scenario_code = str(payload.get("scenario_code") or "cascade_failure")
        steps = int(payload.get("steps") or 6)
        chaos_intensity = float(payload.get("chaos_intensity") or context.get("chaos_score", 0.5) or 0.5)

        topology = self._build_topology(
            [node.model_dump() if hasattr(node, "model_dump") else dict(node) for node in payload.get("nodes", [])],
            [edge.model_dump() if hasattr(edge, "model_dump") else dict(edge) for edge in payload.get("edges", [])],
        )
        simulation = run_simulation(
            initial_state=build_default_state(),
            steps=steps,
            scenario_code=scenario_code,
            chaos_intensity=chaos_intensity,
            policy=lambda state: plan_pipeline(
                {
                    "chaos": float(state.get("metrics", {}).get("chaos_score", chaos_intensity)),
                    "priority": int(context.get("priority", 3)),
                    "risk": context.get("risk", "low"),
                    "shadow_mode": True,
                },
                model=RLModel(input_dim=8, output_dim=4),
                agents=[RestartAgent(), ScaleAgent(), FailoverAgent()],
            ),
        )

        graph_sample = build_graph_sample(
            [
                {
                    "node_id": node["node_id"],
                    "kind": node.get("kind", "node"),
                    "features": node.get("features") or {},
                }
                for node in payload.get("nodes", [])
            ],
            [edge.model_dump() if hasattr(edge, "model_dump") else dict(edge) for edge in payload.get("edges", [])],
            anchor_incident_id=incident_id,
            scenario=scenario_code,
        )
        root_cause = predict_root_cause(FusionPolicy().gnn, graph_sample)
        fusion = predict_action(graph_sample)
        memory_query = build_memory_query_text(
            incident_detail.get("short_description"),
            incident_detail.get("description"),
            context.get("summary"),
            context.get("zone"),
            scenario_code,
            topology.get("system_chaos"),
        )
        retrieved_memories = retrieve_similar_memories(
            db=self.db,
            query_text=memory_query,
            query_embedding=build_query_embedding_from_text(
                incident_detail.get("short_description"),
                incident_detail.get("description"),
                context.get("summary"),
                context.get("zone"),
                scenario_code,
                topology.get("system_chaos"),
                context.get("chaos_score"),
                context.get("priority"),
            ),
            incident_id=incident_id,
            limit=5,
        )

        prediction = self._build_prediction(
            incident_detail=incident_detail,
            context=context,
            topology=topology,
            simulation=simulation,
            scenario_code=scenario_code,
            steps=steps,
            chaos_intensity=chaos_intensity,
        )
        hybrid_reasoning = build_hybrid_reasoning(
            incident_detail=incident_detail or {"sys_id": incident_id},
            context=context,
            topology=topology,
            forecast=prediction["forecast"],
            anomaly_summary=prediction["anomaly_summary"],
            advisory=prediction["advisory"],
            shadow_ai_plan=prediction["shadow_ai_plan"],
            retrieved_memories=retrieved_memories,
        )

        plan_context = {
            "chaos": float(context.get("chaos_score", 0.0) or 0.0),
            "priority": int(context.get("priority", 3) or 3),
            "risk": str(hybrid_reasoning["semantic"]["safety"]["approval_required"] and "high" or "low"),
            "shadow_mode": True,
        }
        plan = plan_pipeline(
            plan_context,
            model=RLModel(input_dim=8, output_dim=4),
            agents=[RestartAgent(), ScaleAgent(), FailoverAgent()],
        )

        series = list(payload.get("series") or [])
        if not series:
            series = [float(snapshot.get("metrics", {}).get("pressure", 0.0) or 0.0) for snapshot in simulation.get("history", [])]
        retraining = retrain_fn(series) if retrain_fn is not None else self._retrain(series)

        memory = {
            "incident_id": incident_id,
            "root_cause": root_cause,
            "action": hybrid_reasoning["recommendation"]["action"],
            "result": "shadow",
            "plan_mode": plan["mode"],
            "plan_status": plan["status"],
            "retraining": retraining.get("status"),
            "observed_at": datetime.now(timezone.utc).isoformat(),
            "retrieved_memories": retrieved_memories,
            "retrieved_memory_count": len(retrieved_memories),
            "memory_query": memory_query,
        }
        stored_memory = memory_sink("cognitive_run", memory) if memory_sink is not None else self._store_memory("cognitive_run", memory)

        return {
            "status": "completed",
            "incident_id": incident_id,
            "graph": topology,
            "gnn": {
                "root_cause": root_cause,
                "fusion": fusion,
            },
            "prediction": prediction,
            "hybrid_reasoning": hybrid_reasoning,
            "plan": plan,
            "memory": stored_memory,
            "retraining": retraining,
        }

    def _build_prediction(
        self,
        *,
        incident_detail: dict[str, Any],
        context: dict[str, Any],
        topology: dict[str, Any],
        simulation: dict[str, Any],
        scenario_code: str,
        steps: int,
        chaos_intensity: float,
    ) -> dict[str, Any]:
        from app.prediction.anomaly import build_prediction_anomaly_summary
        from app.prediction.pipeline import run_prediction_pipeline

        prediction_models = run_prediction_pipeline(
            incident_detail=incident_detail or {"sys_id": context.get("incident_id", "unknown")},
            context=context,
            topology=topology,
            simulation=simulation,
            steps=steps,
        )
        forecast = {
            "trend": "increasing" if prediction_models["markov"]["failure_probability_next_24h"] >= 0.5 else "decreasing",
            "peak": round(float(prediction_models["monte_carlo"]["avg_incident_count"]), 2),
            "mean": round(float(prediction_models["lstm"]["sequence_score"]), 2),
            "confidence": round(float(prediction_models["evaluation"]["consensus"]), 2),
            "points": [
                {
                    "step": index + 1,
                    "value": round(float(point.get("pressure", 0.0) or 0.0), 2),
                    "lower": round(max(0.0, float(point.get("pressure", 0.0) or 0.0) - 5.0), 2),
                    "upper": round(float(point.get("pressure", 0.0) or 0.0) + 5.0, 2),
                    "confidence": round(max(0.5, min(0.95, 0.9 - (index * 0.03))), 2),
                }
                for index, point in enumerate((simulation.get("history") or [])[: max(3, min(steps, 12))])
            ],
        }
        ranked_scenarios = [
            {
                "scenario_code": scenario_code,
                "title": "Cognitive run",
                "recommended_action": "Observe and validate the reasoning chain",
                "expected_impact": "Keeps execution shadow-first and replayable",
                "risk": "low" if chaos_intensity < 0.75 else "medium",
                "confidence": float(prediction_models["evaluation"]["consensus"]),
                "score": float(prediction_models["evaluation"]["consensus"]),
            }
        ]
        anomaly_summary = build_prediction_anomaly_summary(
            forecast=forecast,
            ranked_scenarios=ranked_scenarios,
        )
        shadow_ai_plan = {
            "action_id": 3,
            "action": "do_nothing",
            "root_node": None,
            "influence_score": 0.0,
            "advisory_only": True,
            "reason": "cognitive run stays shadow-first",
        }
        advisory = {
            "root_incident": str(incident_detail.get("sys_id") or context.get("incident_id") or "unknown"),
            "recommended_action": "Observe and validate the reasoning chain",
            "expected_impact": "Provides traceable cognition before any live action",
            "risk": "low" if chaos_intensity < 0.75 else "medium",
            "priority_order": [str(incident_detail.get("number") or context.get("incident_id") or "unknown"), scenario_code],
        }
        return {
            "forecast": forecast,
            "model_breakdown": prediction_models,
            "ranked_scenarios": ranked_scenarios,
            "simulation": simulation,
            "advisory": advisory,
            "anomaly_summary": anomaly_summary,
            "shadow_ai_plan": shadow_ai_plan,
            "topology_intelligence": topology,
            "comparison": {
                "peak_delta": 0.0,
                "mean_delta": 0.0,
                "confidence_delta": 0.0,
                "baseline_trend": forecast["trend"],
                "scenario_trend": forecast["trend"],
            },
        }
