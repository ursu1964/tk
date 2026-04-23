from __future__ import annotations

from pydantic import BaseModel, Field


class EvidenceArtifactRead(BaseModel):
    name: str
    path: str | None = None
    present: bool
    required: bool
    status: str


class ReleaseEvidenceIndexRequest(BaseModel):
    artifacts: dict[str, str | None] = Field(default_factory=dict)
    report: dict = Field(default_factory=dict)
    markdown: str | None = None
    require_allow: bool = True
    required_artifacts: list[str] = Field(default_factory=list)


class ReleaseEvidenceIndexRead(BaseModel):
    complete: bool
    verdict_ok: bool
    missing: list[str]
    warnings: list[str]
    artifacts: list[EvidenceArtifactRead]
    sections: list[str]
    summary: str
