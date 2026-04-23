from __future__ import annotations


def interpret_command(payload: dict) -> dict:
    text = str(payload.get("text", "")).lower()

    if "chaos" in text:
        intent = "check_chaos"
    elif "run analytics" in text or "analytics" in text:
        intent = "run_analytics"
    elif "simulate" in text or "outage" in text:
        intent = "simulate_outage"
    elif "approve" in text:
        intent = "approve_action"
    else:
        intent = "unknown"

    target = payload.get("target")
    scope = payload.get("scope")
    risk_level = payload.get("risk_level", "low")
    requires_approval = bool(payload.get("requires_approval", False))

    return {
        "intent": intent,
        "target": target,
        "scope": scope,
        "risk_level": risk_level,
        "requires_approval": requires_approval,
        "raw_text": text,
    }
