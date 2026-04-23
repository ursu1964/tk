from __future__ import annotations

from sqlalchemy.orm import Session

from app.models.agent_message_event import AgentMessageEvent


class MessageBus:
    def __init__(self, db: Session) -> None:
        self.db = db

    def publish(self, *, source: str, message_type: str, payload: dict, target: str | None = None, status: str = "published") -> AgentMessageEvent:
        row = AgentMessageEvent(source=source, target=target, message_type=message_type, payload=payload, status=status)
        self.db.add(row)
        self.db.commit()
        self.db.refresh(row)
        return row

    def list_messages(self, limit: int = 100) -> list[AgentMessageEvent]:
        return (
            self.db.query(AgentMessageEvent)
            .order_by(AgentMessageEvent.created_at.desc())
            .limit(limit)
            .all()
        )

    def consume(self, target: str | None = None, limit: int = 1) -> list[AgentMessageEvent]:
        query = self.db.query(AgentMessageEvent).filter(AgentMessageEvent.status == "published")
        if target:
            query = query.filter((AgentMessageEvent.target == target) | (AgentMessageEvent.target.is_(None)))
        rows = query.order_by(AgentMessageEvent.created_at.asc()).limit(limit).all()
        for row in rows:
            row.status = "consumed"
            self.db.add(row)
        self.db.commit()
        return rows
