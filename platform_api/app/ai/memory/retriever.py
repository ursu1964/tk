from __future__ import annotations

import json
import math
import re
from datetime import datetime, timezone
from typing import Any, Iterable

from sqlalchemy import or_

from app.ai.memory.embedding_provider import build_embedding_bundle
from app.models.agent_memory import AgentMemory

TOKEN_RE = re.compile(r"[a-z0-9]{3,}")
EMBEDDING_DIM = 16
STOPWORDS = {
    "and",
    "the",
    "for",
    "with",
    "from",
    "that",
    "this",
    "was",
    "were",
    "have",
    "has",
    "had",
    "are",
    "but",
    "not",
    "you",
    "your",
    "our",
    "their",
    "incident",
    "ticket",
    "system",
    "case",
    "memory",
    "action",
    "result",
}

DEFAULT_CONTEXT_TYPES = (
    "cognitive_pipeline",
    "cognitive_run",
    "incident_context",
    "last_decision",
    "analysis_context",
    "decision_preview",
    "shadow_decision",
)


def build_memory_query_text(*parts: Any) -> str:
    values: list[str] = []
    for part in parts:
        if part in (None, ""):
            continue
        if isinstance(part, str):
            values.append(part)
        elif isinstance(part, (int, float, bool)):
            values.append(str(part))
        elif isinstance(part, dict):
            values.extend(build_memory_query_text(*part.values()).split())
        elif isinstance(part, Iterable):
            values.extend(build_memory_query_text(*list(part)).split())
        else:
            values.append(str(part))
    return " ".join(values)


def _normalize_token_text(text: str) -> list[str]:
    return [token for token in TOKEN_RE.findall(text.lower()) if token not in STOPWORDS]


def build_topic_key(*parts: Any) -> str:
    tokens: list[str] = []
    for part in parts:
        if part in (None, ""):
            continue
        if isinstance(part, str):
            tokens.extend(_normalize_token_text(part))
        elif isinstance(part, (int, float, bool)):
            tokens.extend(_normalize_token_text(str(part)))
        elif isinstance(part, dict):
            tokens.extend(build_topic_key(*part.values()).split("-"))
        elif isinstance(part, Iterable):
            tokens.extend(build_topic_key(*list(part)).split("-"))
        else:
            tokens.extend(_normalize_token_text(str(part)))
    if not tokens:
        return ""
    unique_tokens: list[str] = []
    for token in tokens:
        if token not in unique_tokens:
            unique_tokens.append(token)
    return "-".join(unique_tokens[:8])


def _collect_text_tokens(part: Any) -> list[str]:
    tokens: list[str] = []
    if part in (None, ""):
        return tokens
    if isinstance(part, str):
        tokens.extend(_normalize_token_text(part))
    elif isinstance(part, (int, float, bool)):
        tokens.extend(_normalize_token_text(str(part)))
    elif isinstance(part, dict):
        for value in part.values():
            tokens.extend(_collect_text_tokens(value))
    elif isinstance(part, Iterable):
        for value in part:
            tokens.extend(_collect_text_tokens(value))
    else:
        tokens.extend(_normalize_token_text(str(part)))
    return tokens


def build_query_embedding_from_text(*parts: Any, dim: int = EMBEDDING_DIM) -> list[float]:
    bundle = build_embedding_bundle(*parts)
    vector = bundle.get("global_embedding") or []
    if not isinstance(vector, list):
        return [0.0] * dim
    result: list[float] = []
    for value in vector:
        try:
            result.append(float(value))
        except (TypeError, ValueError):
            continue
    if not result:
        return [0.0] * dim
    return result


def _safe_float_list(values: Any) -> list[float]:
    if isinstance(values, dict):
        values = values.get("global_embedding") or values.get("embedding") or values.get("vector")
    if not isinstance(values, list):
        return []
    result: list[float] = []
    for value in values:
        try:
            result.append(float(value))
        except (TypeError, ValueError):
            continue
    return result


def _normalize(vector: list[float]) -> list[float]:
    if not vector:
        return []
    norm = math.sqrt(sum(value * value for value in vector)) or 1.0
    return [value / norm for value in vector]


def _cosine_similarity(left: list[float], right: list[float]) -> float:
    if not left or not right:
        return 0.0
    left_norm = _normalize(left)
    right_norm = _normalize(right)
    if not left_norm or not right_norm:
        return 0.0
    return max(0.0, min(1.0, sum(a * b for a, b in zip(left_norm, right_norm))))


def _row_text(data: dict[str, Any]) -> str:
    parts: list[str] = []
    for key in (
        "incident_id",
        "action",
        "result",
        "summary",
        "reason",
        "note",
        "business_value",
        "why_this_matters",
        "business_effect",
        "learning_note",
        "root_cause",
    ):
        value = data.get(key)
        if isinstance(value, str) and value:
            parts.append(value)
        elif isinstance(value, (int, float, bool)):
            parts.append(str(value))
        elif isinstance(value, dict):
            parts.append(json.dumps(value, sort_keys=True, default=str))
        elif isinstance(value, list):
            parts.extend(str(item) for item in value if item not in (None, ""))
    if not parts:
        parts.append(json.dumps(data, sort_keys=True, default=str))
    return " ".join(parts)


def _build_summary(row: AgentMemory, data: dict[str, Any]) -> str:
    if isinstance(row.summary, str) and row.summary.strip():
        return row.summary.strip()
    summary = data.get("summary")
    if isinstance(summary, str) and summary.strip():
        return summary.strip()
    action = data.get("action")
    result = data.get("result")
    incident_id = data.get("incident_id")
    if isinstance(action, dict):
        action = action.get("action") or action.get("label") or action.get("type")
    if isinstance(result, dict):
        result = result.get("status") or result.get("shadow", {}).get("status") or result.get("live", {}).get("status")
    action_text = str(action or "unknown action")
    result_text = str(result or "unknown result")
    incident_text = str(incident_id or "unknown incident")
    return f"{row.context_type} memory for {incident_text}: {action_text} -> {result_text}"


def _memory_success(data: dict[str, Any]) -> bool | None:
    result = data.get("result")
    if isinstance(result, dict):
        shadow = result.get("shadow")
        if isinstance(shadow, dict) and shadow.get("status") == "simulated":
            return True
        live = result.get("live")
        if isinstance(live, dict) and live.get("status") in {"executed", "completed", "success"}:
            return True
        if result.get("success") is True:
            return True
        if result.get("success") is False:
            return False
    status = data.get("status")
    if isinstance(status, str):
        if status in {"success", "executed", "completed", "simulated"}:
            return True
        if status in {"failed", "blocked", "error"}:
            return False
    return None


def _score_memory(
    *,
    query_tokens: set[str],
    query_embedding: list[float],
    incident_id: str | None,
    query_topic_key: str | None,
    row: AgentMemory,
    data: dict[str, Any],
) -> tuple[float, list[str], float]:
    notes: list[str] = []
    row_text = _row_text(data)
    row_tokens = set(_normalize_token_text(row_text))
    token_overlap = len(query_tokens & row_tokens) / max(1, len(query_tokens))

    row_embedding = _safe_float_list(row.embedding_vector or data.get("embedding"))
    embedding_score = _cosine_similarity(query_embedding, row_embedding) if query_embedding and row_embedding else 0.0

    age_hours = 0.0
    if row.created_at:
        created = row.created_at
        if created.tzinfo is None:
            created = created.replace(tzinfo=timezone.utc)
        age_hours = max(0.0, (datetime.now(timezone.utc) - created).total_seconds() / 3600.0)
    recency_score = math.exp(-age_hours / 96.0)
    if age_hours <= 12:
        notes.append("very recent")
    elif age_hours <= 72:
        notes.append("recent")
    elif age_hours > 168:
        notes.append("stale")

    same_incident_bonus = 0.0
    if incident_id and str(data.get("incident_id") or "") == incident_id:
        same_incident_bonus = 0.2
        notes.append("same incident")

    topic_key_bonus = 0.0
    row_topic_key = str(row.topic_key or data.get("topic_key") or "")
    if query_topic_key and row_topic_key and row_topic_key == query_topic_key:
        topic_key_bonus = 0.15
        notes.append("matching topic")

    context_type_bonus = 0.0
    if row.context_type in {"cognitive_pipeline", "cognitive_run"}:
        context_type_bonus = 0.05
        notes.append("pipeline memory")

    score = (
        (embedding_score * 0.5)
        + (token_overlap * 0.24)
        + (recency_score * 0.18)
        + same_incident_bonus
        + topic_key_bonus
        + context_type_bonus
    )
    score = max(0.0, min(1.0, score))

    success = _memory_success(data)
    if success is True:
        notes.append("successful outcome")
        score = min(1.0, score + 0.12)
    elif success is False:
        notes.append("failed outcome")
        score = max(0.0, score - 0.14)

    if age_hours > 24 * 30:
        score = max(0.0, score - 0.05)
        notes.append("aged beyond 30 days")
    if age_hours > 24 * 90:
        score = max(0.0, score - 0.08)
        notes.append("aged beyond 90 days")
    if age_hours > 24 * 180:
        score = max(0.0, score - 0.12)
        notes.append("aged beyond 180 days")

    if token_overlap < 0.05 and embedding_score < 0.15 and success is not True:
        score = max(0.0, score - 0.08)
        notes.append("low evidence")

    return round(score, 6), notes, age_hours


def retrieve_similar_memories(
    *,
    db,
    query_text: str = "",
    query_embedding: list[float] | None = None,
    incident_id: str | None = None,
    limit: int = 5,
    context_types: tuple[str, ...] = DEFAULT_CONTEXT_TYPES,
) -> list[dict[str, Any]]:
    if db is None:
        return []

    tokens = set(_normalize_token_text(query_text))
    embedding = [float(value) for value in (query_embedding or []) if value is not None]
    topic_key = build_topic_key(query_text)

    query = db.query(AgentMemory).filter(or_(AgentMemory.context_type.in_(context_types), AgentMemory.context_type == "cognitive_pipeline"))
    rows = query.order_by(AgentMemory.created_at.desc()).limit(200).all()

    scored: list[tuple[float, dict[str, Any]]] = []
    for row in rows:
        data = dict(row.data or {})
        score, notes, age_hours = _score_memory(
            query_tokens=tokens,
            query_embedding=embedding,
            incident_id=incident_id,
            query_topic_key=topic_key,
            row=row,
            data=data,
        )
        if not tokens and not embedding and score <= 0.0:
            score = round(min(0.25, 1.0 / (1.0 + len(scored) + 1)), 6)
            notes.append("recency fallback")
        memory_result = {
            "id": str(row.id),
            "context_type": row.context_type,
            "incident_id": str(row.incident_id or data.get("incident_id") or ""),
            "action": row.action or data.get("action"),
            "result": data.get("result"),
            "summary": _build_summary(row, data),
            "score": score,
            "source": "db",
            "success": row.success if row.success is not None else _memory_success(data),
            "freshness": round(max(0.0, 1.0 - (age_hours / 720.0)), 6),
            "age_hours": round(age_hours, 2),
            "created_at": row.created_at.isoformat() if row.created_at else None,
            "match_reasons": notes,
            "topic_key": row.topic_key or data.get("topic_key") or topic_key,
            "data": data,
            "embedding_model": row.embedding_model or data.get("embedding_model"),
            "embedding_version": row.embedding_version or data.get("embedding_version"),
            "embedding_kind": row.embedding_kind or data.get("embedding_kind") or ("semantic" if row.embedding_model and row.embedding_model != "hash_v1" else "heuristic"),
            "match_type": "semantic" if (row.embedding_kind or data.get("embedding_kind")) == "semantic" or (row.embedding_model and row.embedding_model != "hash_v1" and embedding_score >= 0.35) else "heuristic",
        }
        scored.append((score, memory_result))

    scored.sort(key=lambda item: (-item[0], item[1].get("created_at") or ""))
    return [item for _, item in scored[:limit]]
