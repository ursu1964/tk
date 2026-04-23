from __future__ import annotations

import math
from typing import Any


class ChaosLyapunovModule:
    name = "chaos_lyapunov"
    version = "1.0.0"

    def execute(self, data: dict[str, Any], context: dict[str, Any]) -> dict[str, Any]:
        entropy = float(data.get("entropy", 0.0) or 0.0)
        series = [float(item) for item in data.get("time_series", []) if item is not None]
        if len(series) < 2:
            return {
                "entropy": entropy,
                "lyapunov_exponent": 0.0,
                "is_chaotic": False,
                "time_series": series,
            }

        diffs = [abs(series[idx + 1] - series[idx]) for idx in range(len(series) - 1)]
        lyapunov = sum(math.log(diff + 1e-9) for diff in diffs) / len(diffs)

        return {
            "entropy": entropy,
            "lyapunov_exponent": round(float(lyapunov), 6),
            "is_chaotic": lyapunov > 0.0,
            "time_series": series,
        }
