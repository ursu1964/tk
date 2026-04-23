from __future__ import annotations

from datetime import datetime, timezone


def now_version(prefix: str) -> str:
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S%f")
    return f"{prefix}-{stamp}"
