from __future__ import annotations


IMMUTABLE_RULES = {
    "no_high_risk_autonomy_without_approval": True,
    "no_infra_auto_scale_in_prod": True,
    "no_disable_safety_policies": True,
}


def system_instability_detected(*, metrics: dict) -> bool:
    return (
        float(metrics.get("chaos_score", 0.0) or 0.0) > 0.9
        or float(metrics.get("side_effects", 0.0) or 0.0) > 0.2
    )


def kill_switch(*, metrics: dict, autonomy_enabled: bool) -> dict:
    if system_instability_detected(metrics=metrics):
        return {
            "autonomy_enabled": False,
            "reason": "instability detected",
        }
    return {
        "autonomy_enabled": autonomy_enabled,
        "reason": "stable",
    }
