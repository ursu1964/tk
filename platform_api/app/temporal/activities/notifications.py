from __future__ import annotations

from app.core.logging import get_logger

logger = get_logger(__name__)


def send_notification(payload: dict) -> dict:
    logger.info("notification: %s", payload)
    return {"status": "sent", "payload": payload}


def format_response(data: dict) -> dict:
    if "chaos_score" in data:
        score = float(data.get("chaos_score", 0.0) or 0.0)
        return {
            "message": f"Chaos score is {score:.2f}.",
            "detail": data,
        }

    if "prediction" in data:
        return {
            "message": f"Forecast pressure: {data['prediction']}",
            "detail": data,
        }

    if "metrics" in data:
        metrics = data["metrics"]
        return {
            "message": f"Simulation completed with peak {metrics.get('peak', 0)} incidents.",
            "detail": data,
        }

    return {"message": str(data), "detail": data}
