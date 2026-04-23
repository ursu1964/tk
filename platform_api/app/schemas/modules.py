from __future__ import annotations

from pydantic import BaseModel, Field


class ModulePipelineRunRequest(BaseModel):
    pipeline: list[str] = Field(min_length=1)
    input_data: dict = Field(default_factory=dict)
    context: dict = Field(default_factory=dict)


class ModulePipelineRunResponse(BaseModel):
    output: dict
    execution_record: dict
