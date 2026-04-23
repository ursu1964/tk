from __future__ import annotations

from time import perf_counter
from typing import Any

from app.ai.decision import decide
from app.ai.executor import execute
from app.ai.graph_builder import build_graph
from app.ai.graph_transformer import run_graph_transformer
from app.ai.llm_reasoning import run_reasoning
from app.ai.memory.store import store
from app.ai.planner import plan
from app.ai.orchestration.orchestrator import orchestrate
from app.ai.safety.gating import gate
from app.ai.safety.shadow_mode import shadow_execute
from app.ai.swarm.swarm_runner import run_swarm
from app.ai.rl.inference import select_action
from app.core.metrics import pipeline_latency, record_decision, record_pipeline_run
from app.core.observability import log_event, record_metric_snapshot, traced_span


def plan_pipeline(context: dict, *, model=None, agents=None, simulator=None) -> dict:
    mode = orchestrate(context)
    agents = agents or []
    action = {"action": "do_nothing", "source": "rule"}
    if mode == "swarm":
        action = run_swarm(context, agents)
    elif mode == "rl" and model is not None:
        action = {"action": f"rl:{select_action(model, context)}", "source": "rl"}

    risk = str(context.get("risk", "low"))
    approved = bool(context.get("approved", False))
    allowed = gate(action.get("action", "do_nothing"), risk, approved=approved)
    if not allowed:
        return {
            "mode": mode,
            "action": action,
            "status": "blocked",
            "shadow": {"status": "blocked"},
            "allowed": False,
        }

    return {
        "mode": mode,
        "action": action,
        "status": "shadow" if context.get("shadow_mode", True) else "ready",
        "shadow": shadow_execute(action),
        "allowed": True,
    }


def run_pipeline(context: dict[str, Any], *, db=None, model=None, agents=None) -> dict[str, Any]:
    record_pipeline_run()
    started = perf_counter()
    with traced_span("cognitive.pipeline", incident_id=context.get("incident_id"), shadow_mode=context.get("shadow_mode", True)):
        with pipeline_latency.time() if pipeline_latency is not None else _nullcontext():
            graph = build_graph(context)
            log_event("cognitive.graph.built", incident_id=context.get("incident_id"), node_count=graph.get("node_count"), edge_count=graph.get("edge_count"))
            embedding = run_graph_transformer(graph)
            log_event("cognitive.graph.transformer", incident_id=context.get("incident_id"), dominant_node=embedding.get("summary", {}).get("dominant_node"))
            reasoning = run_reasoning(context, {"summary": embedding.get("summary", {}), "node_embeddings": embedding.get("node_embeddings", [])})
            log_event("cognitive.reasoning", incident_id=context.get("incident_id"), mode=reasoning.get("reasoning_mode"), action=reasoning.get("recommended_action"))
            plan_data = plan(reasoning)
            decision = decide(context, plan_data, model=model, agents=agents, db=db)
            record_decision(str(decision.get("action", "do_nothing")))
            log_event("cognitive.decision", incident_id=context.get("incident_id"), mode=decision.get("mode"), action=decision.get("action"))
            if decision.get("audit_record"):
                log_event(
                    "cognitive.audit.decision",
                    incident_id=context.get("incident_id"),
                    audit_id=decision["audit_record"].get("event_id"),
                    policy=decision.get("policy", {}).get("decision"),
                    action=decision.get("action"),
                )
            result = execute(decision["action"], context, db=db)
            log_event("cognitive.execution", incident_id=context.get("incident_id"), status=result.get("status"), mapped_action=result.get("mapped_action"))
            memory = store(context, decision, result, embedding, db=db)
            log_event("cognitive.memory.stored", incident_id=memory.get("incident_id"), memory_id=memory.get("id"))
            if db is not None:
                latency_seconds = round(perf_counter() - started, 6)
                execution_success = 1.0 if bool(result.get("shadow", {}).get("status") == "simulated") else 0.0
                record_metric_snapshot(
                    db,
                    tenant_id=str(context.get("tenant_id") or "default"),
                    metric_name="cognitive.pipeline_runs_total",
                    value=1.0,
                    dimension={
                        "incident_id": context.get("incident_id"),
                        "action": decision.get("action"),
                        "mode": decision.get("mode"),
                        "status": result.get("status"),
                    },
                )
                record_metric_snapshot(
                    db,
                    tenant_id=str(context.get("tenant_id") or "default"),
                    metric_name="cognitive.pipeline_latency_seconds",
                    value=latency_seconds,
                    dimension={
                        "incident_id": context.get("incident_id"),
                        "action": decision.get("action"),
                        "mode": decision.get("mode"),
                        "status": result.get("status"),
                    },
                )
                record_metric_snapshot(
                    db,
                    tenant_id=str(context.get("tenant_id") or "default"),
                    metric_name="cognitive.decision_confidence",
                    value=float(decision.get("confidence", 0.0) or 0.0),
                    dimension={
                        "incident_id": context.get("incident_id"),
                        "action": decision.get("action"),
                        "mode": decision.get("mode"),
                    },
                )
                record_metric_snapshot(
                    db,
                    tenant_id=str(context.get("tenant_id") or "default"),
                    metric_name="cognitive.execution_success",
                    value=execution_success,
                    dimension={
                        "incident_id": context.get("incident_id"),
                        "action": decision.get("action"),
                        "mode": decision.get("mode"),
                        "status": result.get("status"),
                    },
                )
            return {
                "graph": graph,
                "embedding": embedding,
                "reasoning": reasoning,
                "plan": plan_data,
                "decision": decision,
                "result": result,
                "memory": memory,
                "feedback": {
                    "shadow": result.get("shadow", {}),
                    "live": result.get("live", {}),
                    "status": result.get("status", "shadow"),
                },
            }


class _nullcontext:
    def __enter__(self):
        return None

    def __exit__(self, exc_type, exc, tb):
        return False
