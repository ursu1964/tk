import type {
  DeploymentReadiness,
  DeploymentRehearsal,
  LiveRolloutProof,
  ObservabilityVerification,
  ProductionVerification,
  PromotionGate,
  RolloutRehearsal,
  RuntimeHealth,
  SelfHealingReport,
} from "./report";

export type RolloutSnapshot = {
  runtime_health: RuntimeHealth | null;
  deployment_readiness: DeploymentReadiness | null;
  deployment_rehearsal: DeploymentRehearsal | null;
  rollout_rehearsal: RolloutRehearsal | null;
  live_rollout_proof: LiveRolloutProof | null;
  observability_verification: ObservabilityVerification | null;
  promotion_gate: PromotionGate | null;
  production_verification: ProductionVerification | null;
  self_healing: SelfHealingReport | null;
};

export type RollbackExecutionResult = {
  action_id: string;
  execution_id: string;
  incident_id?: string | null;
  status: string;
  verification: {
    verified: boolean;
    reason: string;
  };
  trace: Record<string, unknown>;
  slack_dispatch?: Record<string, unknown>;
  result?: Record<string, unknown>;
};
