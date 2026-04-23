from __future__ import annotations

import json
from pathlib import Path


class ScenarioLoader:
    def load(self, path: str | Path) -> dict:
        with Path(path).open(encoding="utf-8") as handle:
            return json.load(handle)
