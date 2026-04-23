from __future__ import annotations

import hashlib
import json
import random

try:  # pragma: no cover
    import numpy as np
except Exception:  # pragma: no cover
    np = None


def set_seed(seed: int) -> None:
    random.seed(seed)
    if np is not None:
        np.random.seed(seed)


def hash_data(data) -> str:
    payload = json.dumps(data, sort_keys=True, default=str).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()
