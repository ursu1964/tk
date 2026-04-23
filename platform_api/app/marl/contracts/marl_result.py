from __future__ import annotations

from pydantic import BaseModel


class MarlResult(BaseModel):
    marl_run_id: str | None = None
    policy_version_id: str | None = None
    status: str
    summary: list[str]
    recommendations: list[dict]

