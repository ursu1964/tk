from __future__ import annotations


class FailureModels:
    def db_outage(self, state) -> None:
        state.entropy += 2.0
        state.incidents.append({"type": "db_outage", "target": "database"})

    def cascading_failure(self, state) -> None:
        state.entropy *= 1.5
        state.incidents.extend(
            [{"type": "cascade", "target": f"cascade-{idx + 1}"} for idx in range(3)]
        )
