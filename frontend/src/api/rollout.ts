import {
  getDeploymentReadiness,
  getDeploymentRehearsal,
  getLiveRolloutProof,
  getObservabilityVerification,
  getProductionVerification,
  getPromotionGate,
  getRolloutRehearsal,
  getRuntimeHealth,
  getSelfHealingReport,
  requestAgentRollback,
} from "./reports";
import type { RolloutSnapshot, RollbackExecutionResult } from "../types/rollout";

export {
  getDeploymentReadiness,
  getDeploymentRehearsal,
  getLiveRolloutProof,
  getObservabilityVerification,
  getProductionVerification,
  getPromotionGate,
  getRolloutRehearsal,
  getRuntimeHealth,
  getSelfHealingReport,
  requestAgentRollback,
};

export async function loadRolloutSnapshot(): Promise<RolloutSnapshot> {
  const [
    runtimeHealth,
    deploymentReadiness,
    deploymentRehearsal,
    rolloutRehearsal,
    liveRolloutProof,
    observabilityVerification,
    promotionGate,
    productionVerification,
    selfHealing,
  ] = await Promise.all([
    getRuntimeHealth(),
    getDeploymentReadiness(),
    getDeploymentRehearsal(),
    getRolloutRehearsal(),
    getLiveRolloutProof(),
    getObservabilityVerification(),
    getPromotionGate(),
    getProductionVerification(),
    getSelfHealingReport(),
  ]);

  return {
    runtime_health: runtimeHealth,
    deployment_readiness: deploymentReadiness,
    deployment_rehearsal: deploymentRehearsal,
    rollout_rehearsal: rolloutRehearsal,
    live_rollout_proof: liveRolloutProof,
    observability_verification: observabilityVerification,
    promotion_gate: promotionGate,
    production_verification: productionVerification,
    self_healing: selfHealing,
  };
}

export type { RollbackExecutionResult };
