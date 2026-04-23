from __future__ import annotations

from collections import defaultdict

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.action_outcome import ActionOutcome
from app.models.incident_application_link import IncidentApplicationLink
from app.models.incident_server_link import IncidentServerLink
from app.models.server_application_link import ServerApplicationLink
from app.services.topology_service import TopologyService


class TopologyIntelligenceService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.topology = TopologyService(db)

    def _node_key(self, kind: str, value: str) -> str:
        return f"{kind}:{value}"

    def _incident_sets(self) -> dict[str, set[str]]:
        node_incidents: dict[str, set[str]] = defaultdict(set)

        server_links = self.db.execute(select(IncidentServerLink)).scalars().all()
        application_links = self.db.execute(select(IncidentApplicationLink)).scalars().all()

        for link in server_links:
            if link.server and link.incident:
                node_incidents[self._node_key("server", link.server.hostname)].add(str(link.incident.sys_id))

        for link in application_links:
            if link.application and link.incident:
                node_incidents[self._node_key("application", link.application.name)].add(str(link.incident.sys_id))

        return node_incidents

    def _counterfactual_impact(
        self,
        *,
        system_chaos: float,
        node: str,
        effective_chaos: float,
        learned_gain: float,
        observations: int,
    ) -> dict:
        intervention_strength = min(0.4, max(0.05, effective_chaos * 0.25 + learned_gain * 0.15))
        predicted_after = round(max(0.0, system_chaos - intervention_strength), 4)
        confidence = round(min(0.95, 0.5 + (learned_gain * 0.12) + (observations * 0.03)), 4)
        return {
            "node": node,
            "recommended_action": "targeted_remediation" if effective_chaos >= 0.5 else "monitor",
            "system_chaos_before": round(system_chaos, 4),
            "system_chaos_after": predicted_after,
            "predicted_delta": round(predicted_after - system_chaos, 4),
            "confidence": confidence,
        }

    def learn(self) -> dict:
        topology = self.topology.build_status()
        node_incidents = self._incident_sets()
        learned_edge_weights: dict[str, float] = {}
        node_influence: dict[str, float] = defaultdict(float)
        hidden_dependencies: list[dict] = []

        for src, destinations in topology["graph"].items():
            source_set = node_incidents.get(src, set())
            for dst in destinations:
                dest_set = node_incidents.get(dst, set())
                shared = len(source_set & dest_set)
                source_count = max(1, len(source_set))
                base_weight = 0.2 + (shared / source_count) * 0.6
                learned_weight = round(min(0.95, max(0.05, base_weight)), 4)
                edge_key = f"{src}->{dst}"
                learned_edge_weights[edge_key] = learned_weight
                node_influence[src] += learned_weight
                node_influence[dst] += learned_weight * 0.5
                hidden_dependencies.append(
                    {
                        "source": src,
                        "target": dst,
                        "weight": learned_weight,
                        "shared_incidents": shared,
                    }
                )

        outcomes = self.db.execute(select(ActionOutcome)).scalars().all()
        intervention_gains: dict[str, float] = defaultdict(float)
        intervention_counts: dict[str, int] = defaultdict(int)

        for outcome in outcomes:
            context = outcome.context or {}
            result = outcome.outcome or {}
            target = context.get("target") or context.get("service") or context.get("node")
            if not target:
                continue

            before = float(result.get("chaos_before", result.get("before_chaos", 0.0)) or 0.0)
            after = float(result.get("chaos_after", result.get("after_chaos", before)) or before)
            gain = max(0.0, before - after)
            intervention_gains[str(target)] += gain
            intervention_counts[str(target)] += 1

        best_interventions = []
        counterfactuals = []
        for node, score in topology["effective_chaos"].items():
            learned_gain = intervention_gains.get(node, 0.0)
            intervention_count = intervention_counts.get(node, 0)
            intervention_score = round(max(0.0, float(score) - (learned_gain * 0.5)), 4)
            counterfactuals.append(
                self._counterfactual_impact(
                    system_chaos=float(topology["system_chaos"]),
                    node=node,
                    effective_chaos=float(score),
                    learned_gain=learned_gain,
                    observations=intervention_count,
                )
            )
            best_interventions.append(
                {
                    "node": node,
                    "kind": node.split(":", 1)[0] if ":" in node else "unknown",
                    "effective_chaos": round(float(score), 4),
                    "learned_gain": round(learned_gain, 4),
                    "intervention_score": intervention_score,
                    "observations": intervention_count,
                }
            )

        best_interventions.sort(key=lambda item: item["intervention_score"], reverse=True)
        hidden_dependencies.sort(key=lambda item: item["weight"], reverse=True)
        counterfactuals.sort(key=lambda item: item["system_chaos_after"])

        return {
            "learned_edge_weights": learned_edge_weights,
            "node_influence": {node: round(score, 4) for node, score in node_influence.items()},
            "hidden_dependencies": hidden_dependencies[:20],
            "best_interventions": best_interventions[:5],
            "counterfactuals": counterfactuals[:5],
            "graph_learning_source": "incident co-occurrence + action outcomes",
            "causal_note": "lower intervention_score indicates stronger candidate for targeted remediation",
        }
