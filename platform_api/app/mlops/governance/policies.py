from __future__ import annotations

from app.mlops.governance.drift_policy import detect_drift


def model_policy(model) -> dict:
    require_approval = getattr(model, "environment", "local") == "prod"
    drift_score = float(getattr(model, "drift_score", 0.0) or 0.0)
    degraded = drift_score > 0.3
    return {
        "require_approval": require_approval,
        "degraded": degraded,
        "advisory_only": degraded or require_approval,
        "reason": "drift breach" if degraded else "production approval required" if require_approval else "model is safe for local inference",
    }


def safe_inference(context: dict, model=None) -> dict:
    if model is None or model_policy(model).get("degraded"):
        return {
            "source": "fallback",
            "prediction": context.get("pressure", 0),
            "reason": "fallback forecast",
            "mode": "advisory",
        }

    if hasattr(model, "predict"):
        prediction = model.predict([float(context.get("pressure", 0))])
    else:
        prediction = getattr(model, "metrics", {}).get("predicted_pressure", context.get("pressure", 0))
    return {
        "source": "active_model",
        "prediction": prediction,
        "reason": "active model forecast",
        "mode": "active" if not model_policy(model).get("advisory_only") else "advisory",
    }
