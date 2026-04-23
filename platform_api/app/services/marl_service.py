from __future__ import annotations

import random
import uuid
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.action_outcome import ActionOutcome
from app.models.marl_episode import MarlEpisode
from app.models.marl_policy_version import MarlPolicyVersion
from app.models.marl_recommendation import MarlRecommendation
from app.models.marl_shadow_decision import MarlShadowDecision
from app.models.marl_training_run import MarlTrainingRun
from app.models.evolution_log import EvolutionLog
from app.models.evolution_strategy_snapshot import EvolutionStrategySnapshot
from app.models.incident import Incident
from app.marl.agents.baseline_policy import select_actions
from app.marl.env.reward import compute_reward
from app.marl.env.state_builder import build_state
from app.marl.inference.recommendation_builder import build_recommendations
from app.marl.inference.shadow_runner import run_shadow
from app.runtime.autonomy.policy_engine import evaluate_risk
from app.marl.testing.payload_generator import build_marl_job_payload
from app.services.observability_service import ObservabilityService
from app.services.topology_intelligence_service import TopologyIntelligenceService
from app.services.topology_service import TopologyService
from app.domain.topology.graph import ServiceGraph
from app.domain.topology.propagation import propagate_chaos


class MarlService:
    ACTIONS = ("scale_k8s", "restart_service", "throttle", "do_nothing")

    def __init__(self, db: Session) -> None:
        self.db = db
        self.observability = ObservabilityService(db)
        self.topology = TopologyService(db)
        self.topology_intelligence = TopologyIntelligenceService(db)

    def _current_snapshot(self, *, approved_only: bool = True) -> EvolutionStrategySnapshot | None:
        query = self.db.query(EvolutionStrategySnapshot).filter(EvolutionStrategySnapshot.component == "marl_control")
        if approved_only:
            query = query.filter(EvolutionStrategySnapshot.status.in_(("validated", "active")))
        return (
            query.order_by(EvolutionStrategySnapshot.created_at.desc())
            .first()
        )

    def _default_weights(self) -> dict[str, float]:
        return {"scale_k8s": 0.35, "restart_service": 0.30, "throttle": 0.20, "do_nothing": 0.15}

    def _load_weights(self) -> dict[str, float]:
        snapshot = self._current_snapshot(approved_only=True)
        weights = dict(self._default_weights())
        if snapshot and isinstance(snapshot.weights, dict):
            for key, value in snapshot.weights.items():
                if key in weights:
                    weights[key] = float(value)
        return self._normalize(weights)

    def _normalize(self, weights: dict[str, float]) -> dict[str, float]:
        total = sum(max(0.0, float(value)) for value in weights.values()) or 1.0
        return {key: round(max(0.0, float(value)) / total, 4) for key, value in weights.items()}

    def _build_graph(self, topology: dict) -> ServiceGraph:
        graph = ServiceGraph()
        for node, metrics in topology.get("base_chaos", {}).items():
            graph.add_service(node, {"base_chaos": metrics})
        for src, destinations in topology.get("graph", {}).items():
            if src not in graph.nodes:
                graph.add_service(src, {})
            for dst in destinations:
                if dst not in graph.nodes:
                    graph.add_service(dst, {})
                graph.add_dependency(src, dst)
        return graph

    def _pressure_to_ratio(self, pressure: float) -> float:
        return min(1.0, max(0.0, pressure / 100.0))

    def _build_marl_state(self) -> dict:
        observability = self.observability.get_status()
        topology = self.topology.build_status()
        summary = {
            "ticket_count": int(self.db.query(Incident).count()),
            "active_incidents": int(self.db.query(Incident).filter(Incident.active.is_(True)).count()),
            "business_risk": float(observability.get("chaos", 0.0) or 0.0),
            "pending_approvals": 0,
            "advisory_backlog": len(self._candidate_nodes(self.topology_intelligence.learn())),
        }
        return build_state(observability=observability, topology=topology, summary=summary)

    def _next_policy_version(self, policy_name: str) -> str:
        latest = (
            self.db.query(MarlPolicyVersion)
            .filter(MarlPolicyVersion.policy_name == policy_name)
            .order_by(MarlPolicyVersion.created_at.desc())
            .first()
        )
        if latest and isinstance(latest.version, str) and latest.version.startswith("v"):
            try:
                return f"v{int(latest.version[1:]) + 1}"
            except ValueError:
                return f"v{uuid.uuid4().hex[:8]}"
        if latest:
            return f"v{uuid.uuid4().hex[:8]}"
        return "v1"

    def _latest_policy(self, policy_name: str) -> MarlPolicyVersion | None:
        return (
            self.db.query(MarlPolicyVersion)
            .filter(MarlPolicyVersion.policy_name == policy_name)
            .filter(MarlPolicyVersion.status.in_(("active", "validated", "candidate")))
            .order_by(MarlPolicyVersion.created_at.desc())
            .first()
        )

    def train_policy(
        self,
        *,
        policy_name: str,
        dataset_version: str,
        environment: str,
        parameters: dict,
    ) -> dict:
        run = MarlTrainingRun(
            policy_name=policy_name,
            dataset_version=dataset_version,
            environment=environment,
            status="running",
            parameters=parameters,
            metrics={},
            started_at=datetime.now(timezone.utc),
        )
        self.db.add(run)
        self.db.commit()
        self.db.refresh(run)

        marl_state = self._build_marl_state()
        baseline_actions = select_actions(marl_state)
        reward = compute_reward(marl_state, marl_state, baseline_actions)
        metrics = {
            "mean_reward": round(float(reward), 4),
            "dataset_size": int(marl_state.get("global", {}).get("ticket_count", 0)),
            "policy_name": policy_name,
        }
        run.status = "completed"
        run.metrics = metrics
        run.completed_at = datetime.now(timezone.utc)
        self.db.add(run)
        self.db.commit()
        self.db.refresh(run)

        version = self._next_policy_version(policy_name)
        policy_version = MarlPolicyVersion(
            policy_name=policy_name,
            version=version,
            status="candidate",
            artifact_path=f"artifacts/{policy_name}/{version}.json",
            metrics=metrics,
        )
        self.db.add(policy_version)
        self.db.commit()
        self.db.refresh(policy_version)

        episode = MarlEpisode(
            marl_run_id=run.id,
            scenario_id=None,
            reward=float(reward),
            steps=max(1, len(baseline_actions)),
            metrics={"actions": baseline_actions},
        )
        self.db.add(episode)
        self.db.add(
            EvolutionLog(
                component="marl_control",
                version_from="v0",
                version_to=version,
                change={
                    "action": "train_policy",
                    "policy_name": policy_name,
                    "dataset_version": dataset_version,
                    "environment": environment,
                },
                outcome=metrics,
            )
        )
        self.db.commit()

        return {
            "marl_run_id": str(run.id),
            "policy_version_id": str(policy_version.id),
            "status": run.status,
            "metrics": metrics,
            "summary": [
                f"trained {policy_name} on {dataset_version}",
                f"version {version}",
                "status candidate",
            ],
        }

    def enqueue_training_job(
        self,
        *,
        policy_name: str,
        dataset_version: str,
        environment: str,
        parameters: dict,
        partition_key: str,
        job_id: uuid.UUID,
        analysis_id: uuid.UUID,
        scenario_id: uuid.UUID,
        workspace_id: uuid.UUID,
        requested_by: str | None = None,
        priority: int = 3,
    ) -> dict:
        return build_marl_job_payload(
            job_type="marl_train",
            environment=environment,
            partition_key=partition_key,
            anchors={
                "analysis_id": analysis_id,
                "scenario_id": scenario_id,
                "workspace_id": workspace_id,
                "job_id": job_id,
            },
            input_payload={
                "payload": {
                    "policy_name": policy_name,
                    "dataset_version": dataset_version,
                    "environment": environment,
                    "parameters": parameters,
                }
            },
            metadata={
                "requested_by": requested_by,
                "priority": priority,
            },
            job_id=job_id,
        )

    def enqueue_shadow_job(
        self,
        *,
        analysis_id: str | None,
        scenario_id: str | None,
        policy_version_id: str | None,
        partition_key: str,
        job_id: uuid.UUID,
        requested_by: str | None = None,
        workspace_id: uuid.UUID | None = None,
        priority: int = 3,
    ) -> dict:
        return build_marl_job_payload(
            job_type="marl_shadow",
            environment="local",
            partition_key=partition_key,
            anchors={
                "analysis_id": analysis_id or job_id,
                "scenario_id": scenario_id or job_id,
                "workspace_id": workspace_id or job_id,
                "job_id": job_id,
            },
            input_payload={
                "payload": {
                    "analysis_id": analysis_id,
                    "scenario_id": scenario_id,
                    "policy_version_id": policy_version_id,
                }
            },
            metadata={
                "requested_by": requested_by,
                "priority": priority,
            },
            job_id=job_id,
        )

    def enqueue_recommendation_job(
        self,
        *,
        analysis_id: str | None,
        scenario_id: str | None,
        policy_version_id: str | None,
        partition_key: str,
        job_id: uuid.UUID,
        requested_by: str | None = None,
        workspace_id: uuid.UUID | None = None,
        priority: int = 3,
    ) -> dict:
        return build_marl_job_payload(
            job_type="marl_recommendation",
            environment="local",
            partition_key=partition_key,
            anchors={
                "analysis_id": analysis_id or job_id,
                "scenario_id": scenario_id or job_id,
                "workspace_id": workspace_id or job_id,
                "job_id": job_id,
            },
            input_payload={
                "payload": {
                    "analysis_id": analysis_id,
                    "scenario_id": scenario_id,
                    "policy_version_id": policy_version_id,
                }
            },
            metadata={
                "requested_by": requested_by,
                "priority": priority,
            },
            job_id=job_id,
        )

    def _persist_recommendations(
        self,
        *,
        recommendations: list[dict],
        policy: MarlPolicyVersion,
        marl_state: dict,
    ) -> list[dict]:
        persisted: list[dict] = []
        rows: list[MarlRecommendation] = []
        for item in recommendations:
            row = MarlRecommendation(
                analysis_id=uuid.UUID(item["analysis_id"]) if item.get("analysis_id") else None,
                scenario_id=uuid.UUID(item["scenario_id"]) if item.get("scenario_id") else None,
                policy_version_id=policy.id,
                target_node_id=item["target_node_id"],
                proposed_action=item["proposed_action"],
                rationale=item["rationale"],
                risk_level=item["risk_level"],
                status=item["status"],
                score=float(item.get("score", 0.0)),
            )
            rows.append(row)
            self.db.add(row)

        self.db.flush()

        for row in rows:
            persisted.append(
                {
                    "id": str(row.id),
                    "analysis_id": str(row.analysis_id) if row.analysis_id else None,
                    "scenario_id": str(row.scenario_id) if row.scenario_id else None,
                    "policy_version_id": str(row.policy_version_id),
                    "target_node_id": row.target_node_id,
                    "proposed_action": row.proposed_action,
                    "rationale": row.rationale,
                    "risk_level": row.risk_level,
                    "status": row.status,
                    "created_at": row.created_at.isoformat(),
                    "score": row.score,
                }
            )

        return persisted

    def generate_recommendations(
        self,
        *,
        analysis_id: str | None,
        scenario_id: str | None,
        policy_version_id: str | None,
    ) -> dict:
        policy = None
        if policy_version_id:
            policy = self.db.query(MarlPolicyVersion).filter(MarlPolicyVersion.id == policy_version_id).first()
        if policy is None:
            policy = self._latest_policy("topology_marl_v1")
        if policy is None:
            trained = self.train_policy(
                policy_name="topology_marl_v1",
                dataset_version="local_snapshot_v1",
                environment="local",
                parameters={"episodes": 10, "gamma": 0.95, "epsilon": 0.1},
            )
            policy = self.db.query(MarlPolicyVersion).filter(MarlPolicyVersion.id == uuid.UUID(trained["policy_version_id"])).first()

        marl_state = self._build_marl_state()
        recommendations = build_recommendations(
            state=marl_state,
            policy_version_id=str(policy.id),
            analysis_id=analysis_id,
            scenario_id=scenario_id,
        )
        persisted = self._persist_recommendations(recommendations=recommendations, policy=policy, marl_state=marl_state)
        self.db.commit()

        return {
            "policy_version": {
                "id": str(policy.id),
                "policy_name": policy.policy_name,
                "version": policy.version,
                "status": policy.status,
                "metrics": policy.metrics,
            },
            "recommendations": persisted,
            "summary": [
                f"policy {policy.version}",
                f"recommendations {len(persisted)}",
                "recommendation mode only",
            ],
        }

    def shadow_run(
        self,
        *,
        analysis_id: str | None,
        scenario_id: str | None,
        policy_version_id: str | None,
    ) -> dict:
        policy = None
        if policy_version_id:
            policy = self.db.query(MarlPolicyVersion).filter(MarlPolicyVersion.id == policy_version_id).first()
        if policy is None:
            policy = self._latest_policy("topology_marl_v1")
        if policy is None:
            trained = self.train_policy(
                policy_name="topology_marl_v1",
                dataset_version="local_snapshot_v1",
                environment="local",
                parameters={"episodes": 10, "gamma": 0.95, "epsilon": 0.1},
            )
            policy = self.db.query(MarlPolicyVersion).filter(MarlPolicyVersion.id == uuid.UUID(trained["policy_version_id"])).first()

        marl_state = self._build_marl_state()
        shadow = run_shadow(
            state=marl_state,
            policy_version_id=str(policy.id),
            analysis_id=analysis_id,
            scenario_id=scenario_id,
        )
        recommendations = build_recommendations(
            state=marl_state,
            policy_version_id=str(policy.id),
            analysis_id=analysis_id,
            scenario_id=scenario_id,
        )

        try:
            persisted = self._persist_recommendations(recommendations=recommendations, policy=policy, marl_state=marl_state)
            decision = MarlShadowDecision(
                recommendation_id=uuid.UUID(persisted[0]["id"]) if persisted else uuid.uuid4(),
                baseline_action=shadow["baseline_action"],
                marl_action=shadow["marl_action"],
                actual_outcome={
                    "policy_version_id": str(policy.id),
                    "state": marl_state.get("global", {}),
                    "recommendation_ids": [row["id"] for row in persisted],
                },
                comparison={
                    **shadow["comparison"],
                    "recommendation_count": len(persisted),
                },
            )
            self.db.add(decision)
            self.db.add(
                EvolutionLog(
                    component="marl_control",
                    version_from=policy.version,
                    version_to=policy.version,
                    change={
                        "action": "shadow_run",
                        "analysis_id": analysis_id,
                        "scenario_id": scenario_id,
                        "policy_version_id": str(policy.id),
                    },
                    outcome=shadow,
                )
            )
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise

        return {
            "policy_version": {
                "id": str(policy.id),
                "policy_name": policy.policy_name,
                "version": policy.version,
                "status": policy.status,
                "metrics": policy.metrics,
            },
            "recommendations": persisted,
            "shadow_comparison": {
                "recommendation_id": str(decision.recommendation_id),
                "baseline_action": decision.baseline_action,
                "marl_action": decision.marl_action,
                "actual_outcome": decision.actual_outcome,
                "comparison": decision.comparison,
            },
            "summary": [
                f"policy {policy.version}",
                f"recommendations {len(persisted)}",
                "shadow mode only",
            ],
        }

    def list_recommendations(self, *, status: str | None = None, limit: int = 20) -> list[dict]:
        query = self.db.query(MarlRecommendation).order_by(MarlRecommendation.created_at.desc())
        if status:
            query = query.filter(MarlRecommendation.status == status)
        rows = query.limit(limit).all()
        return [
            {
                "id": str(row.id),
                "analysis_id": str(row.analysis_id) if row.analysis_id else None,
                "scenario_id": str(row.scenario_id) if row.scenario_id else None,
                "policy_version_id": str(row.policy_version_id),
                "target_node_id": row.target_node_id,
                "proposed_action": row.proposed_action,
                "rationale": row.rationale,
                "risk_level": row.risk_level,
                "status": row.status,
                "created_at": row.created_at.isoformat(),
                "score": row.score,
            }
            for row in rows
        ]

    def get_latest_shadow_comparison(self) -> dict | None:
        decision = (
            self.db.query(MarlShadowDecision)
            .order_by(MarlShadowDecision.created_at.desc())
            .first()
        )
        if decision is None:
            return None
        return {
            "recommendation_id": str(decision.recommendation_id),
            "baseline_action": decision.baseline_action,
            "marl_action": decision.marl_action,
            "actual_outcome": decision.actual_outcome,
            "comparison": decision.comparison,
        }

    def promote_policy(self, policy_version_id: uuid.UUID, actor: str | None, note: str | None) -> dict | None:
        policy = self.db.query(MarlPolicyVersion).filter(MarlPolicyVersion.id == policy_version_id).first()
        if policy is None:
            return None
        policy.status = "active"
        policy.approved_by = actor
        policy.approved_at = datetime.now(timezone.utc)
        self.db.add(policy)
        self.db.add(
            EvolutionLog(
                component="marl_control",
                version_from=policy.version,
                version_to=policy.version,
                change={
                    "action": "promote_policy",
                    "actor": actor,
                    "note": note,
                },
                outcome={"status": policy.status},
            )
        )
        self.db.commit()
        self.db.refresh(policy)
        return {
            "policy_version_id": str(policy.id),
            "status": policy.status,
            "actor": actor,
            "note": note,
        }

    def _candidate_nodes(self, topology_intelligence: dict) -> list[str]:
        nodes = [item["node"] for item in topology_intelligence.get("best_interventions", [])]
        if nodes:
            return nodes[:3]
        return list(self.topology.build_status().get("effective_chaos", {}).keys())[:3]

    def _simulate_action(self, *, graph: ServiceGraph, topology: dict, action: str, target: str) -> dict:
        base_chaos = {node: float(score) for node, score in topology.get("effective_chaos", {}).items()}
        before_global = float(topology.get("system_chaos", 0.0))
        before_target = float(base_chaos.get(target, before_global))
        dependents = graph.edges.get(target, [])
        next_base = dict(base_chaos)

        if action == "scale_k8s":
            next_base[target] = max(0.0, before_target * 0.78)
            for node in dependents:
                next_base[node] = max(0.0, next_base.get(node, 0.0) * 0.90)
        elif action == "restart_service":
            next_base[target] = max(0.0, before_target * 0.72)
        elif action == "throttle":
            next_base[target] = max(0.0, before_target * 0.82)
            for node in next_base:
                next_base[node] = max(0.0, next_base[node] * 0.96)
        elif action == "do_nothing":
            next_base[target] = before_target

        effective_after = propagate_chaos(graph, next_base, damping=0.25, iterations=2)
        after_global = max(effective_after.values()) if effective_after else 0.0
        after_target = float(effective_after.get(target, before_target))

        pressure = float(topology.get("pressure", 0.0))
        after_pressure = max(0.0, pressure - ((before_target - after_target) * 22.0))
        before_sla = float(topology.get("sla_breaches", 0.0))
        after_sla = max(0.0, before_sla - ((before_target - after_target) * 2.0))

        local_gain = max(0.0, before_target - after_target)
        global_gain = max(0.0, before_global - after_global)
        action_cost = {"scale_k8s": 0.20, "restart_service": 0.15, "throttle": 0.10, "do_nothing": 0.0}.get(action, 0.1)
        reward = round((global_gain * 3.0) + (local_gain * 1.5) - (after_sla * 0.15) - action_cost, 4)
        risk = evaluate_risk(
            {
                "chaos": after_global,
                "pressure": after_pressure,
                "criticality": 0.8 if target.startswith("server:") else 0.65,
                "blast_radius": min(1.0, len(dependents) / 5.0),
                "urgency": self._pressure_to_ratio(pressure),
            }
        )

        return {
            "action": action,
            "target": target,
            "dependents": dependents,
            "before_global": round(before_global, 4),
            "after_global": round(after_global, 4),
            "before_target": round(before_target, 4),
            "after_target": round(after_target, 4),
            "pressure_before": round(pressure, 4),
            "pressure_after": round(after_pressure, 4),
            "sla_before": round(before_sla, 4),
            "sla_after": round(after_sla, 4),
            "local_gain": round(local_gain, 4),
            "global_gain": round(global_gain, 4),
            "reward": reward,
            "risk": risk,
        }

    def _update_weights(self, weights: dict[str, float], action: str, reward: float) -> dict[str, float]:
        next_weights = dict(weights)
        current = float(next_weights.get(action, 0.0))
        learning_rate = 0.08
        next_weights[action] = current + (learning_rate * reward)
        return self._normalize(next_weights)

    def _record_cycle(
        self,
        *,
        from_version: str,
        to_version: str,
        action_result: dict,
        weights: dict[str, float],
        mode: str,
        exploration_rate: float,
    ) -> EvolutionStrategySnapshot:
        snapshot = EvolutionStrategySnapshot(
            component="marl_control",
            strategy_code="marl_policy",
            version=to_version,
            weights=weights,
            metrics={
                "mode": mode,
                "exploration_rate": exploration_rate,
                "reward": action_result["reward"],
                "before_global": action_result["before_global"],
                "after_global": action_result["after_global"],
                "local_gain": action_result["local_gain"],
                "global_gain": action_result["global_gain"],
                "risk": action_result["risk"],
            },
            status="shadow" if mode == "shadow" else "candidate",
            score=float(action_result["reward"]),
        )
        self.db.add(snapshot)
        self.db.commit()
        self.db.refresh(snapshot)

        self.db.add(
            EvolutionLog(
                component="marl_control",
                version_from=from_version,
                version_to=to_version,
                change={
                    "action": action_result["action"],
                    "target": action_result["target"],
                    "weights": weights,
                    "mode": mode,
                },
                outcome=action_result,
            )
        )
        self.db.commit()

        self.db.add(
            ActionOutcome(
                action="marl_policy",
                context={
                    "mode": mode,
                    "action": action_result["action"],
                    "target": action_result["target"],
                    "risk_level": action_result["risk"]["risk_level"],
                },
                outcome=action_result,
            )
        )
        self.db.commit()

        return snapshot

    def run_cycle(self, *, exploration_rate: float = 0.1, mode: str = "shadow") -> dict:
        status = self.observability.get_status()
        topology = self.topology.build_status()
        intelligence = self.topology_intelligence.learn()
        graph = self._build_graph(topology)
        weights = self._load_weights()
        candidates: list[dict] = []

        target_nodes = self._candidate_nodes(intelligence)
        for target in target_nodes:
            for action in self.ACTIONS:
                simulated = self._simulate_action(graph=graph, topology=topology, action=action, target=target)
                score = simulated["reward"] + (weights.get(action, 0.0) * 2.0)
                risk_level = simulated["risk"]["risk_level"]
                requires_approval = simulated["risk"]["requires_approval"] or action == "scale_k8s"
                allowed = simulated["risk"]["allowed"] and action != "scale_k8s"
                candidates.append(
                    {
                        **simulated,
                        "score": round(score, 4),
                        "allowed": allowed,
                        "requires_approval": requires_approval,
                        "policy_decision": "auto" if allowed else "approval",
                    }
                )

        candidates.sort(key=lambda item: (item["score"], item["local_gain"], -item["risk"]["risk_score"]), reverse=True)

        if candidates and random.random() < max(0.0, min(1.0, exploration_rate)):
            selected = random.choice(candidates[: min(3, len(candidates))])
            selection_mode = "explore"
        else:
            selected = candidates[0] if candidates else {
                "action": "do_nothing",
                "target": "none",
                "score": 0.0,
                "reward": 0.0,
                "risk": {"risk_level": "low", "risk_score": 0.0, "requires_approval": False, "allowed": True},
                "local_gain": 0.0,
                "global_gain": 0.0,
                "policy_decision": "auto",
                "allowed": True,
                "requires_approval": False,
                "before_global": float(topology.get("system_chaos", 0.0)),
                "after_global": float(topology.get("system_chaos", 0.0)),
                "before_target": 0.0,
                "after_target": 0.0,
                "pressure_before": float(status.get("latest_pressure", 0.0)),
                "pressure_after": float(status.get("latest_pressure", 0.0)),
                "sla_before": float(status.get("breach_series", [{}])[0].get("value", 0.0) if status.get("breach_series") else 0.0),
                "sla_after": float(status.get("breach_series", [{}])[0].get("value", 0.0) if status.get("breach_series") else 0.0),
            }
            selection_mode = "exploit"

        current_snapshot = self._current_snapshot(approved_only=True)
        next_version_index = 1
        if current_snapshot and isinstance(current_snapshot.version, str) and current_snapshot.version.startswith("v"):
            try:
                next_version_index = int(current_snapshot.version[1:]) + 1
            except ValueError:
                next_version_index = 1
        elif current_snapshot is not None:
            next_version_index = 2
        version = f"v{next_version_index}"
        previous_version = current_snapshot.version if current_snapshot is not None else "v0"
        updated_weights = self._update_weights(weights, selected["action"], float(selected["reward"]))
        snapshot = self._record_cycle(
            from_version=previous_version,
            to_version=version,
            action_result=selected,
            weights=updated_weights,
            mode=mode,
            exploration_rate=exploration_rate,
        )

        summary = [
            f"shadow mode: {mode == 'shadow'}",
            f"selection mode: {selection_mode}",
            f"target: {selected['target']}",
            f"action: {selected['action']}",
            f"reward: {selected['reward']}",
            f"approval: {'required' if selected['requires_approval'] else 'not required'}",
        ]

        return {
            "mode": mode,
            "exploration_rate": exploration_rate,
            "policy": {
                "snapshot_id": str(snapshot.id),
                "version": snapshot.version,
                "status": snapshot.status,
                "weights": snapshot.weights,
                "score": snapshot.score,
            },
            "state": {
                "chaos": status.get("chaos", 0.0),
                "local_chaos": status.get("local_chaos", 0.0),
                "pressure": status.get("latest_pressure", 0.0),
                "system_chaos": topology.get("system_chaos", 0.0),
                "node_count": topology.get("node_count", 0),
                "edge_count": topology.get("edge_count", 0),
                "prometheus_ok": status.get("prometheus_ok", False),
            },
            "candidates": candidates[:5],
            "selected": selected,
            "summary": summary,
            "topology_intelligence": intelligence,
        }

    def list_overview(self) -> dict:
        snapshots = (
            self.db.query(EvolutionStrategySnapshot)
            .filter(EvolutionStrategySnapshot.component == "marl_control")
            .order_by(EvolutionStrategySnapshot.created_at.desc())
            .all()
        )
        logs = (
            self.db.query(EvolutionLog)
            .filter(EvolutionLog.component == "marl_control")
            .order_by(EvolutionLog.created_at.desc())
            .all()
        )
        outcomes = (
            self.db.query(ActionOutcome)
            .filter(ActionOutcome.action == "marl_policy")
            .order_by(ActionOutcome.created_at.desc())
            .all()
        )
        policy_snapshot = self._current_snapshot(approved_only=True)
        policy_metrics = policy_snapshot.metrics if policy_snapshot and isinstance(policy_snapshot.metrics, dict) else {}
        latest_mode = str(policy_metrics.get("mode", "shadow"))
        latest_exploration_rate = float(policy_metrics.get("exploration_rate", 0.1) or 0.1)

        return {
            "mode": latest_mode,
            "exploration_rate": latest_exploration_rate,
            "policy": {
                "snapshot_id": str(policy_snapshot.id) if policy_snapshot else None,
                "version": policy_snapshot.version if policy_snapshot else "v0",
                "status": policy_snapshot.status if policy_snapshot else "untrained",
                "weights": policy_snapshot.weights if policy_snapshot else self._default_weights(),
                "score": policy_snapshot.score if policy_snapshot else 0.0,
            },
            "snapshots": [
                {
                    "id": str(item.id),
                    "component": item.component,
                    "strategy_code": item.strategy_code,
                    "version": item.version,
                    "weights": item.weights,
                    "metrics": item.metrics,
                    "status": item.status,
                    "score": item.score,
                    "created_at": item.created_at.isoformat(),
                }
                for item in snapshots
            ],
            "logs": [
                {
                    "id": str(item.id),
                    "component": item.component,
                    "version_from": item.version_from,
                    "version_to": item.version_to,
                    "change": item.change,
                    "outcome": item.outcome,
                    "created_at": item.created_at.isoformat(),
                }
                for item in logs
            ],
            "outcomes": [
                {
                    "id": str(item.id),
                    "action": item.action,
                    "context": item.context,
                    "outcome": item.outcome,
                    "created_at": item.created_at.isoformat(),
                }
                for item in outcomes
            ],
            "summary": [
                f"latest policy version: {policy_snapshot.version if policy_snapshot else 'v0'}",
                f"latest policy status: {policy_snapshot.status if policy_snapshot else 'untrained'}",
                f"mode: {latest_mode}",
                f"exploration rate: {latest_exploration_rate}",
                "production execution: blocked",
            ],
        }

    def approve_snapshot(self, snapshot_id: uuid.UUID, actor: str | None, note: str | None) -> dict | None:
        snapshot = self.db.query(EvolutionStrategySnapshot).filter(EvolutionStrategySnapshot.id == snapshot_id).first()
        if snapshot is None:
            return None

        snapshot.status = "validated"
        self.db.add(snapshot)
        self.db.commit()
        self.db.refresh(snapshot)

        self.db.add(
            EvolutionLog(
                component="marl_control",
                version_from=snapshot.version,
                version_to=snapshot.version,
                change={"action": "approve_snapshot", "actor": actor, "note": note},
                outcome={"status": "validated"},
            )
        )
        self.db.commit()
        return {
            "snapshot_id": str(snapshot.id),
            "status": snapshot.status,
            "actor": actor,
            "note": note,
        }

    def reject_snapshot(self, snapshot_id: uuid.UUID, actor: str | None, note: str | None) -> dict | None:
        snapshot = self.db.query(EvolutionStrategySnapshot).filter(EvolutionStrategySnapshot.id == snapshot_id).first()
        if snapshot is None:
            return None

        snapshot.status = "rejected"
        self.db.add(snapshot)
        self.db.commit()
        self.db.refresh(snapshot)

        self.db.add(
            EvolutionLog(
                component="marl_control",
                version_from=snapshot.version,
                version_to=snapshot.version,
                change={"action": "reject_snapshot", "actor": actor, "note": note},
                outcome={"status": "candidate"},
            )
        )
        self.db.commit()
        return {
            "snapshot_id": str(snapshot.id),
            "status": snapshot.status,
            "actor": actor,
            "note": note,
        }
