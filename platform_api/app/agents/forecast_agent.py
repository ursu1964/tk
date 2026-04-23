from __future__ import annotations

from app.agents.core.base_agent import BaseAgent
from app.services.mlops_service import MlopsService


class ForecastAgent(BaseAgent):
    name = "forecast_agent"

    def __init__(self, mlops: MlopsService) -> None:
        self.mlops = mlops

    def forecast(self, context: dict) -> dict:
        return self.mlops.safe_predict(context)

    def process(self, event: dict) -> dict:
        return self.forecast(event.get("payload", {}))
