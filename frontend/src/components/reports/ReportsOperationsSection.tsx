import DeadLetterQueueCard from "./DeadLetterQueueCard";
import DeploymentReadinessCard from "./DeploymentReadinessCard";
import DeploymentRehearsalCard from "./DeploymentRehearsalCard";
import FailureIsolationCard from "./FailureIsolationCard";
import LiveRolloutProofCard from "./LiveRolloutProofCard";
import ObservabilityVerificationCard from "./ObservabilityVerificationCard";
import PromotionGateCard from "./PromotionGateCard";
import SelfHealingCard from "./SelfHealingCard";
import ProductionVerificationCard from "./ProductionVerificationCard";
import RecoveryControlsCard from "./RecoveryControlsCard";
import RolloutRehearsalCard from "./RolloutRehearsalCard";
import RuntimeHealthCard from "./RuntimeHealthCard";
import RuntimeQueueCard from "./RuntimeQueueCard";
import type {
  AnalyticsJobStatus,
  DeadLetterRecord,
  DeploymentReadiness,
  DeploymentRehearsal,
  LiveRolloutProof,
  ObservabilityVerification,
  SelfHealingReport,
  PromotionGate,
  ProductionVerification,
  RolloutRehearsal,
  RuntimeHealth,
} from "../../types/report";

type Props = {
  runtimeHealth: RuntimeHealth | null;
  deploymentReadiness: DeploymentReadiness | null;
  deploymentRehearsal: DeploymentRehearsal | null;
  rolloutRehearsal: RolloutRehearsal | null;
  liveRolloutProof: LiveRolloutProof | null;
  observabilityVerification: ObservabilityVerification | null;
  selfHealingReport: SelfHealingReport | null;
  promotionGate: PromotionGate | null;
  productionVerification: ProductionVerification | null;
  deadLetters: DeadLetterRecord[];
  selectedRecoveryJobId: string | null;
  analyticsJobId: string | null;
  analyticsJobStatus: AnalyticsJobStatus | null;
  onRecoveryAction: (action: "replay" | "cancel" | "reset_retry") => void;
  onEnqueueAnalyticsJob: () => void;
  onRefreshAnalyticsJobStatus: () => void;
};

export default function ReportsOperationsSection({
  runtimeHealth,
  deploymentReadiness,
  deploymentRehearsal,
  rolloutRehearsal,
  liveRolloutProof,
  observabilityVerification,
  selfHealingReport,
  promotionGate,
  productionVerification,
  deadLetters,
  selectedRecoveryJobId,
  analyticsJobId,
  analyticsJobStatus,
  onRecoveryAction,
  onEnqueueAnalyticsJob,
  onRefreshAnalyticsJobStatus,
}: Props) {
  return (
    <>
      <div className="grid grid-cols-1 gap-6 xl:grid-cols-2">
        <RuntimeHealthCard data={runtimeHealth} />
        <DeploymentReadinessCard data={deploymentReadiness} />
      </div>
      <DeploymentRehearsalCard data={deploymentRehearsal} />
      <RolloutRehearsalCard data={rolloutRehearsal} />
      <LiveRolloutProofCard data={liveRolloutProof} />
      <ObservabilityVerificationCard data={observabilityVerification} />
      <SelfHealingCard data={selfHealingReport} />
      <PromotionGateCard data={promotionGate} />
      <ProductionVerificationCard data={productionVerification} />

      <div className="grid grid-cols-1 gap-6 xl:grid-cols-2">
        <DeadLetterQueueCard items={deadLetters} />
        <FailureIsolationCard
          items={[
            "One job failure must not stop worker batch execution.",
            "Terminal failures must transition into dead-letter state.",
            "Recovery actions must be explicit and auditable.",
          ]}
        />
      </div>

      <RecoveryControlsCard
        selectedJobId={selectedRecoveryJobId}
        onReplay={() => onRecoveryAction("replay")}
        onCancel={() => onRecoveryAction("cancel")}
        onResetRetry={() => onRecoveryAction("reset_retry")}
      />

      <RuntimeQueueCard
        jobId={analyticsJobId}
        status={analyticsJobStatus}
        onEnqueue={onEnqueueAnalyticsJob}
        onRefresh={onRefreshAnalyticsJobStatus}
      />
    </>
  );
}
