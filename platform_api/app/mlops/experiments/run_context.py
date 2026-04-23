from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class TrainingContext:
    seed: int = 42
    dataset_version: Optional[str] = None
    feature_version: Optional[str] = None
    code_version: Optional[str] = None
    notes: list[str] = field(default_factory=list)
