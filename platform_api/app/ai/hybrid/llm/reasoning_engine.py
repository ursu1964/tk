from __future__ import annotations

from typing import Any, Callable


class SemanticReasoner:
    def reason(self, prompt: dict[str, Any], llm_client: Callable[[dict[str, Any]], dict[str, Any]] | None = None) -> dict[str, Any]:
        if llm_client is not None:
            return llm_client(prompt)

        context = prompt.get("context", {})
        cmdb = context.get("cmdb", {})
        retrieved_memories = context.get("retrieved_memories") or []
        advisory = context.get("advisory", {})
        anomaly = context.get("anomaly", {})
        forecast = context.get("forecast", {})
        dominant_node = context.get("dominant_node")
        dominant_kind = context.get("dominant_kind")
        topology_pressure = float(context.get("topology_pressure") or 0.0)
        owner_team = str(cmdb.get("owner_team") or "").strip() or None
        criticality = str(cmdb.get("criticality") or "").strip() or None
        customer_facing = bool(cmdb.get("customer_facing")) if cmdb.get("customer_facing") is not None else None
        blast_radius = str(cmdb.get("blast_radius") or "").strip() or None
        business_effect = str(cmdb.get("business_effect") or "").strip() or None
        cmdb_source = str(cmdb.get("source") or "local").strip() or "local"
        recommended_action = str(advisory.get("recommended_action") or "do_nothing")
        risk = str(advisory.get("risk") or "low")
        forecast_trend = str(forecast.get("trend") or "stable")
        risk_band = str(anomaly.get("risk_band") or "low")
        anomaly_confidence = float(anomaly.get("confidence") or 0.0)
        approval_required = risk in {"medium", "high"} or anomaly_confidence < 0.6
        memory_support = 0
        memory_caution = 0
        strongest_memory = None
        strongest_score = 0.0
        if isinstance(retrieved_memories, list):
            for memory in retrieved_memories:
                if not isinstance(memory, dict):
                    continue
                score = float(memory.get("score") or 0.0)
                if score >= strongest_score:
                    strongest_score = score
                    strongest_memory = memory
                if str(memory.get("action") or "").lower() == recommended_action.lower():
                    if memory.get("success") is True:
                        memory_support += 1
                    elif memory.get("success") is False:
                        memory_caution += 1

        if customer_facing:
            business_value = "This recommendation protects a customer-facing dependency and can reduce follow-on incidents."
        elif dominant_kind in {"server", "application"}:
            business_value = "This recommendation protects an important dependency and can reduce follow-on incidents."
        elif dominant_kind in {"database", "db"}:
            business_value = "This recommendation protects a shared data path and can prevent repeated downtime across multiple services."
        elif topology_pressure >= 0.75:
            business_value = "This recommendation targets a hot dependency, so it can lower blast radius and speed up recovery."
        else:
            business_value = "This recommendation reduces operational noise and helps keep recovery work focused."
        if memory_support > memory_caution and strongest_memory:
            business_value = (
                f"{business_value} Similar past cases support this move, especially {strongest_memory.get('summary') or 'the strongest matching case'}."
            )
        elif memory_caution > memory_support and strongest_memory:
            business_value = (
                f"{business_value} Similar past cases also show caution, so this recommendation should be tested carefully before approval."
            )

        if risk in {"high", "medium"}:
            safe_alternatives = [
                "keep_shadow_mode",
                "simulate_before_execute",
                "request_manual_approval",
                "reduce_scope_to_single_service",
            ]
        else:
            safe_alternatives = [
                "simulate_before_execute",
                "keep_shadow_mode",
                "review_topology_dependencies",
            ]

        explanation = (
            f"Topology attention concentrates on {dominant_node or 'the incident core'} "
            f"({dominant_kind or 'node'}). Forecast trend is {forecast_trend}, "
            f"while anomaly risk remains {risk_band}. CMDB source is {cmdb_source}."
        )
        alternatives = list(safe_alternatives)
        if approval_required and "request_manual_approval" not in alternatives:
            alternatives.insert(0, "request_manual_approval")

        why_this_matters = (
            f"Because {dominant_node or 'the active dependency'} is carrying the highest attention, "
            f"this action should change the direction of pressure without widening the blast radius."
        )
        if forecast_trend == "increasing":
            why_this_matters = (
                f"Because the forecast is trending upward, this action matters more for preventing the next wave of pressure on "
                f"{dominant_node or 'the active dependency'}."
            )
        if business_effect:
            why_this_matters = f"{business_effect} {why_this_matters}"
        if strongest_memory:
            why_this_matters = f"{why_this_matters} Similar memory: {strongest_memory.get('summary') or strongest_memory.get('action') or 'prior case'}."

        return {
            "reasoning_mode": "shadow",
            "explanation": explanation,
            "recommended_action": recommended_action,
            "alternatives": alternatives,
            "safe_alternatives": safe_alternatives,
            "business_value": business_value,
            "why_this_matters": why_this_matters,
            "human_approval_required": approval_required,
            "confidence": round(min(0.95, max(0.35, anomaly_confidence + 0.22)), 2),
            "approval_required": approval_required,
            "cmdb_source": cmdb_source,
            "cmdb_context": {
                "owner_team": owner_team,
                "criticality": criticality,
                "customer_facing": customer_facing,
                "blast_radius": blast_radius,
                "business_effect": business_effect,
                "source": cmdb_source,
            },
            "retrieved_memories": [
                {
                    "id": memory.get("id"),
                    "context_type": memory.get("context_type"),
                    "incident_id": memory.get("incident_id"),
                    "action": memory.get("action"),
                    "result": memory.get("result"),
                    "summary": memory.get("summary"),
                    "score": memory.get("score"),
                    "source": memory.get("source"),
                    "success": memory.get("success"),
                    "created_at": memory.get("created_at"),
                    "match_reasons": memory.get("match_reasons", []),
                }
                for memory in (retrieved_memories or [])
                if isinstance(memory, dict)
            ],
            "safety": {
                "advisory_only": True,
                "approval_required": approval_required,
                "rollback_aware": True,
            },
            "semantic_tags": [
                str(dominant_kind or "node"),
                forecast_trend,
                risk_band,
            ],
        }
