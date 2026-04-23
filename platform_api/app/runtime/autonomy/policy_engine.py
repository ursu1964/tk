from __future__ import annotations


def evaluate_policy(action: str, context: dict):
    if context.get("environment") != "prod" and action == "SCALE_ANALYTICS_WORKERS":
        return False

    if action == "SCALE_ANALYTICS_WORKERS":
        return "REQUIRES_APPROVAL"

    if action == "CHANGE_FREEZE":
        return "REQUIRES_APPROVAL"

    if action in {"ESCALATE_ONCALL", "DEEP_ANALYSIS"}:
        return True

    return False


def evaluate_risk(input_data: dict) -> dict:
    chaos = float(input_data.get("chaos", input_data.get("chaos_score", 0.0)) or 0.0)
    pressure = float(input_data.get("pressure", 0.0) or 0.0)
    criticality = float(input_data.get("criticality", 0.5) or 0.5)
    blast_radius = float(input_data.get("blast_radius", 0.3) or 0.3)
    urgency = float(input_data.get("urgency", 0.5) or 0.5)

    risk_score = (
        (chaos * 0.35)
        + (pressure * 0.25)
        + (criticality * 0.20)
        + (blast_radius * 0.10)
        + (urgency * 0.10)
    )

    if risk_score > 0.75:
        risk_level = "high"
    elif risk_score > 0.4:
        risk_level = "medium"
    else:
        risk_level = "low"

    return {
        "risk_score": round(risk_score, 4),
        "risk_level": risk_level,
        "requires_approval": risk_level == "high",
        "allowed": risk_level == "low",
    }
