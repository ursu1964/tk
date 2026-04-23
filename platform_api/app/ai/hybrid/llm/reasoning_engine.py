from __future__ import annotations

from typing import Any, Callable


class SemanticReasoner:
    def reason(self, prompt: dict[str, Any], llm_client: Callable[[dict[str, Any]], dict[str, Any]] | None = None) -> dict[str, Any]:
        if llm_client is not None:
            return llm_client(prompt)

        context = prompt.get("context", {})
        advisory = context.get("advisory", {})
        anomaly = context.get("anomaly", {})
        forecast = context.get("forecast", {})
        dominant_node = context.get("dominant_node")
        dominant_kind = context.get("dominant_kind")
        recommended_action = str(advisory.get("recommended_action") or "do_nothing")
        risk = str(advisory.get("risk") or "low")
        forecast_trend = str(forecast.get("trend") or "stable")
        risk_band = str(anomaly.get("risk_band") or "low")
        anomaly_confidence = float(anomaly.get("confidence") or 0.0)

        explanation = (
            f"Topology attention concentrates on {dominant_node or 'the incident core'} "
            f"({dominant_kind or 'node'}). Forecast trend is {forecast_trend}, "
            f"while anomaly risk remains {risk_band}."
        )
        alternatives = [
            "simulate_before_execute",
            "keep_shadow_mode",
            "review_topology_dependencies",
        ]
        if risk in {"medium", "high"} or anomaly_confidence < 0.6:
            alternatives.insert(0, "request_manual_approval")

        return {
            "reasoning_mode": "shadow",
            "explanation": explanation,
            "recommended_action": recommended_action,
            "alternatives": alternatives,
            "confidence": round(min(0.95, max(0.35, anomaly_confidence + 0.22)), 2),
            "approval_required": risk in {"medium", "high"} or anomaly_confidence < 0.6,
            "safety": {
                "advisory_only": True,
                "approval_required": risk in {"medium", "high"} or anomaly_confidence < 0.6,
                "rollback_aware": True,
            },
            "semantic_tags": [
                str(dominant_kind or "node"),
                forecast_trend,
                risk_band,
            ],
        }
