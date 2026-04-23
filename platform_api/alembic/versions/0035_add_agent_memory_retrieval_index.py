"""add agent memory retrieval index

Revision ID: 0035_add_agent_memory_retrieval_index
Revises: 0034_add_autonomy_shadow_decisions
Create Date: 2026-04-23 00:00:00.000000
"""

from __future__ import annotations

import re
from datetime import datetime, timezone

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision = "0035_add_agent_memory_retrieval_index"
down_revision = "0034_add_autonomy_shadow_decisions"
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


def _success_value(data: dict) -> bool | None:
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


def upgrade() -> None:
    op.add_column("agent_memory", sa.Column("incident_id", sa.String(length=100), nullable=True))
    op.add_column("agent_memory", sa.Column("topic_key", sa.String(length=255), nullable=True))
    op.add_column("agent_memory", sa.Column("action", sa.String(length=200), nullable=True))
    op.add_column("agent_memory", sa.Column("result_status", sa.String(length=100), nullable=True))
    op.add_column("agent_memory", sa.Column("success", sa.Boolean(), nullable=True))
    op.add_column("agent_memory", sa.Column("summary", sa.String(length=500), nullable=True))

    op.create_index("ix_agent_memory_incident_id", "agent_memory", ["incident_id"])
    op.create_index("ix_agent_memory_topic_key", "agent_memory", ["topic_key"])
    op.create_index("ix_agent_memory_action", "agent_memory", ["action"])
    op.create_index("ix_agent_memory_result_status", "agent_memory", ["result_status"])
    op.create_index("ix_agent_memory_success", "agent_memory", ["success"])

    bind = op.get_bind()
    rows = bind.execute(sa.text("SELECT id, data, created_at FROM agent_memory")).fetchall()
    for row in rows:
        data = dict(row.data or {})
        incident_id = str(data.get("incident_id") or "")
        action_value = data.get("action")
        if isinstance(action_value, dict):
            action_value = action_value.get("action") or action_value.get("label") or action_value.get("type")
        action_text = str(action_value or "")
        result_status = _result_status(data)
        success = _success_value(data)
        summary = data.get("summary")
        if not isinstance(summary, str) or not summary.strip():
            summary = f"{incident_id or 'unknown'} {action_text or 'action'} {result_status or 'result'}"
        topic_key = data.get("topic_key")
        if not isinstance(topic_key, str) or not topic_key.strip():
            topic_key = _topic_key(incident_id, action_text, result_status, summary)
        bind.execute(
            sa.text(
                """
                UPDATE agent_memory
                   SET incident_id = :incident_id,
                       topic_key = :topic_key,
                       action = :action,
                       result_status = :result_status,
                       success = :success,
                       summary = :summary
                 WHERE id = :id
                """
            ),
            {
                "id": row.id,
                "incident_id": incident_id or None,
                "topic_key": topic_key or None,
                "action": action_text or None,
                "result_status": result_status,
                "success": success,
                "summary": summary[:500],
            },
        )


def downgrade() -> None:
    op.drop_index("ix_agent_memory_success", table_name="agent_memory")
    op.drop_index("ix_agent_memory_result_status", table_name="agent_memory")
    op.drop_index("ix_agent_memory_action", table_name="agent_memory")
    op.drop_index("ix_agent_memory_topic_key", table_name="agent_memory")
    op.drop_index("ix_agent_memory_incident_id", table_name="agent_memory")
    op.drop_column("agent_memory", "summary")
    op.drop_column("agent_memory", "success")
    op.drop_column("agent_memory", "result_status")
    op.drop_column("agent_memory", "action")
    op.drop_column("agent_memory", "topic_key")
    op.drop_column("agent_memory", "incident_id")
