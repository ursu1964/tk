from __future__ import annotations

from pydantic import BaseModel, Field


class AgentExecutionWebhookRequest(BaseModel):
    type: str
    source: str
    payload: dict = Field(default_factory=dict)
    trace_context: dict = Field(default_factory=dict)


class AgentExecutionWebhookRead(BaseModel):
    accepted: bool
    event_type: str
    source: str
    agent_result: dict = Field(default_factory=dict)
