from __future__ import annotations

from math import sqrt
from typing import Any

from app.ai.memory.retriever import build_topic_key

SEMANTIC_MEMORY: list[dict[str, Any]] = []


def _normalize(vector: list[float]) -> list[float]:
    norm = sqrt(sum(value * value for value in vector)) or 1.0
    return [round(value / norm, 6) for value in vector]


def store(context: dict[str, Any], action: dict[str, Any] | str, result: dict[str, Any], embedding: dict[str, Any], db=None) -> dict[str, Any]:
    vector = [float(value) for value in (embedding.get("global_embedding") or [])]
    incident_id = str(context.get("incident_id") or context.get("incident_detail", {}).get("sys_id") or "unknown")
    action_name = str(action.get("action") if isinstance(action, dict) else action)
    result_status = str(result.get("status", "shadow"))
    success = bool(result.get("shadow", {}).get("status") == "simulated" or result.get("live", {}).get("status") in {"executed", "completed", "success"})
    summary = f"{incident_id} {action_name} {result_status}"
    topic_key = build_topic_key(
        incident_id,
        action_name,
        result_status,
        context.get("summary"),
        context.get("zone"),
        context.get("risk"),
        result.get("shadow", {}).get("reason"),
        result.get("live", {}).get("status"),
    )
    record = {
        "incident_id": incident_id,
        "action": action,
        "result": result,
        "embedding": vector,
        "summary": summary,
        "topic_key": topic_key,
        "success": success,
    }
    SEMANTIC_MEMORY.append(
        {
            "incident_id": record["incident_id"],
            "embedding": _normalize(vector),
            "action": action,
            "result": result,
            "summary": summary,
            "topic_key": topic_key,
            "success": success,
        }
    )
    if db is not None:
        from app.models.action_outcome import ActionOutcome
        from app.models.agent_memory import AgentMemory

        row = AgentMemory(
            context_type="cognitive_pipeline",
            incident_id=incident_id,
            topic_key=topic_key,
            action=action_name,
            result_status=result_status,
            success=success,
            summary=summary[:500],
            data={
                "incident_id": record["incident_id"],
                "action": action,
                "result": result,
                "embedding": vector,
                "summary": summary,
                "topic_key": topic_key,
                "success": success,
            },
        )
        db.add(row)
        db.add(
            ActionOutcome(
                action=str(action.get("action") if isinstance(action, dict) else action),
                context={
                    "incident_id": record["incident_id"],
                    "mode": action.get("mode") if isinstance(action, dict) else "shadow",
                    "decision_confidence": action.get("confidence") if isinstance(action, dict) else None,
                    "action": action,
                },
                outcome={
                    "success": bool(result.get("shadow", {}).get("status") == "simulated"),
                    "status": result.get("status", "shadow"),
                    "shadow": result.get("shadow", {}),
                    "live": result.get("live", {}),
                },
            )
        )
        db.commit()
        db.refresh(row)
        record["id"] = str(row.id)
        record["created_at"] = row.created_at.isoformat()
    return record


def search(query_embedding: list[float], *, limit: int = 5) -> list[dict[str, Any]]:
    normalized = _normalize([float(value) for value in query_embedding])
    scored: list[tuple[float, dict[str, Any]]] = []
    for item in SEMANTIC_MEMORY:
        stored = item.get("embedding") or []
        score = sum(a * b for a, b in zip(normalized, stored))
        scored.append((score, item))
    scored.sort(key=lambda entry: entry[0], reverse=True)
    return [{"score": round(score, 6), **item} for score, item in scored[:limit]]
