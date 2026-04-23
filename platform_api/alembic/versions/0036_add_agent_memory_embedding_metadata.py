"""add agent memory embedding metadata

Revision ID: 0036_add_agent_memory_embedding_metadata
Revises: 0035_add_agent_memory_retrieval_index
Create Date: 2026-04-23 00:00:00.000000
"""

from __future__ import annotations

import re

from alembic import op
import sqlalchemy as sa


revision = "0036_add_agent_memory_embedding_metadata"
down_revision = "0035_add_agent_memory_retrieval_index"
branch_labels = None
depends_on = None


TOKEN_RE = re.compile(r"[a-z0-9]{3,}")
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


def _tokenize(text: str) -> list[str]:
    return [token for token in TOKEN_RE.findall(text.lower()) if token not in STOPWORDS]


def _topic_key(*parts: object) -> str:
    tokens: list[str] = []
    for part in parts:
        if part in (None, ""):
            continue
        if isinstance(part, str):
            tokens.extend(_tokenize(part))
        elif isinstance(part, (int, float, bool)):
            tokens.extend(_tokenize(str(part)))
        else:
            tokens.extend(_tokenize(str(part)))
    unique_tokens: list[str] = []
    for token in tokens:
        if token not in unique_tokens:
            unique_tokens.append(token)
    return "-".join(unique_tokens[:8])


def _safe_embedding(data: dict) -> list[float] | None:
    values = data.get("embedding") or data.get("global_embedding") or data.get("vector")
    if not isinstance(values, list):
        return None
    result: list[float] = []
    for value in values:
        try:
            result.append(float(value))
        except (TypeError, ValueError):
            continue
    return result or None


def _result_status(data: dict) -> str | None:
    result = data.get("result")
    if isinstance(result, dict):
        shadow = result.get("shadow")
        if isinstance(shadow, dict) and shadow.get("status"):
            return str(shadow.get("status"))
        live = result.get("live")
        if isinstance(live, dict) and live.get("status"):
            return str(live.get("status"))
        if result.get("status"):
            return str(result.get("status"))
    if data.get("result_status"):
        return str(data.get("result_status"))
    if data.get("status"):
        return str(data.get("status"))
    return None


def upgrade() -> None:
    op.add_column("agent_memory", sa.Column("embedding_vector", sa.JSON(), nullable=True))
    op.add_column("agent_memory", sa.Column("embedding_model", sa.String(length=100), nullable=True))
    op.add_column("agent_memory", sa.Column("embedding_version", sa.String(length=50), nullable=True))
    op.add_column("agent_memory", sa.Column("embedding_kind", sa.String(length=50), nullable=True))
    op.create_index("ix_agent_memory_embedding_model", "agent_memory", ["embedding_model"])
    op.create_index("ix_agent_memory_embedding_version", "agent_memory", ["embedding_version"])
    op.create_index("ix_agent_memory_embedding_kind", "agent_memory", ["embedding_kind"])

    bind = op.get_bind()
    rows = bind.execute(sa.text("SELECT id, data, incident_id, action, result_status, summary, topic_key FROM agent_memory")).fetchall()
    for row in rows:
        data = dict(row.data or {})
        action_value = row.action or data.get("action")
        if isinstance(action_value, dict):
            action_value = action_value.get("action") or action_value.get("label") or action_value.get("type")
        action_text = str(action_value or "")
        result_status = row.result_status or _result_status(data)
        summary = row.summary or data.get("summary") or f"{row.incident_id or 'unknown'} {action_text or 'action'} {result_status or 'result'}"
        topic_key = _topic_key(action_text, result_status, summary, data.get("memory_query"), data.get("root_cause"))
        embedding = _safe_embedding(data)
        bind.execute(
            sa.text(
                """
                UPDATE agent_memory
                   SET embedding_vector = :embedding_vector,
                       embedding_model = :embedding_model,
                       embedding_version = :embedding_version,
                       embedding_kind = :embedding_kind,
                       topic_key = :topic_key
                 WHERE id = :id
                """
            ),
            {
                "id": row.id,
                "embedding_vector": embedding,
                "embedding_model": data.get("embedding_model") or ("hash_v1" if embedding is not None else None),
                "embedding_version": data.get("embedding_version") or ("1" if embedding is not None else None),
                "embedding_kind": data.get("embedding_kind") or ("heuristic" if embedding is not None else None),
                "topic_key": topic_key or None,
            },
        )


def downgrade() -> None:
    op.drop_index("ix_agent_memory_embedding_kind", table_name="agent_memory")
    op.drop_index("ix_agent_memory_embedding_version", table_name="agent_memory")
    op.drop_index("ix_agent_memory_embedding_model", table_name="agent_memory")
    op.drop_column("agent_memory", "embedding_kind")
    op.drop_column("agent_memory", "embedding_version")
    op.drop_column("agent_memory", "embedding_model")
    op.drop_column("agent_memory", "embedding_vector")
