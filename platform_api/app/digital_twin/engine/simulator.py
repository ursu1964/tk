from __future__ import annotations


class TwinSimulator:
    def __init__(self, engine) -> None:
        self.engine = engine

    def run(self, state, steps: int = 10) -> list[dict]:
        history = []
        for _ in range(steps):
            result = self.engine.step(state)
            history.append(
                {
                    "entropy": state.entropy,
                    "incident_count": len(state.incidents),
                    "time": state.time,
                    "analysis": result["analysis"],
                }
            )
        return history
