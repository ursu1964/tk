import type {
  AnalyticsSummaryReport,
  ReportSnapshotListItem,
  ReportSnapshotRead,
} from "../types/reports";
import type {
  ActionCenterAnalysis,
  ActionCenterAnalysisRequest,
  AgentExecutionRequest,
  AgentExecutionResult,
  AgentRollbackRequest,
  AgentRollbackResult,
  AlertFlowRequest,
  AlertFlowResult,
  AutonomyDashboard,
  AutonomyHistory,
  AutonomyShadowStatus,
  AutonomyMlDashboard,
  AutonomyMlHistory,
  AgentDashboard,
  SimulationCompare,
  SimulationPolicyTest,
  SimulationRun,
  SimulationRunRequest,
  ReportDeliveryPlane,
  ReportControlPlane,
  ReportGovernance,
  ReportPack,
  ReportOutboundPlane,
  ReportDeliveryMetrics,
  ReportDeliveryExecution,
  RuntimeHealth,
  DeadLetterRecord,
  DeploymentReadiness,
  DeploymentRehearsal,
  LiveRolloutProof,
  ProductionVerification,
  ObservabilityVerification,
  SelfHealingReport,
  RolloutRehearsal,
  ScalePlane,
  PromotionGate,
  AnalyticsJobStatus,
  EvolutionOverview,
  EvolutionEvaluateRequest,
  EvolutionKillSwitch,
  MLOpsBacktest,
  MLOpsLineage,
  MLOpsOverview,
  MLOpsPromotion,
  MLOpsRollback,
  MarlOverview,
  MarlJobStatus,
  MarlRecommendation,
  MarlShadowComparison,
  MarlRunResult,
  MarlQueuedJob,
  MarlTrainingRun,
} from "../types/report";
import { getApiBaseUrl } from "./base";

const API_BASE = getApiBaseUrl();

export async function getAnalyticsSummaryReport(): Promise<AnalyticsSummaryReport> {
  const response = await fetch(`${API_BASE}/reports/preview/analytics-summary`);
  if (!response.ok) {
    throw new Error(`Failed to fetch report: ${response.status}`);
  }
  return response.json() as Promise<AnalyticsSummaryReport>;
}

export async function getReportPreview(preset = "7d"): Promise<ReportPack> {
  const response = await fetch(`${API_BASE}/reports/preview?preset=${encodeURIComponent(preset)}`);
  if (!response.ok) {
    throw new Error(`Failed to load report preview: ${response.status}`);
  }
  return response.json() as Promise<ReportPack>;
}

export async function getPrintPack(preset = "7d"): Promise<ReportPack> {
  const response = await fetch(`${API_BASE}/reports/print-pack?preset=${encodeURIComponent(preset)}`);
  if (!response.ok) {
    throw new Error(`Failed to load print pack: ${response.status}`);
  }
  return response.json() as Promise<ReportPack>;
}

export async function createReportPackSnapshot(preset = "7d"): Promise<ReportSnapshotListItem> {
  const response = await fetch(
    `${API_BASE}/reports/snapshots/report-pack?preset=${encodeURIComponent(preset)}`,
    { method: "POST" },
  );
  if (!response.ok) {
    throw new Error(`Failed to create report pack snapshot: ${response.status}`);
  }
  return response.json() as Promise<ReportSnapshotListItem>;
}

export async function initReportGovernance(snapshotId: string): Promise<ReportGovernance> {
  const response = await fetch(`${API_BASE}/reports/snapshots/${snapshotId}/governance/init`, {
    method: "POST",
  });
  if (!response.ok) {
    throw new Error("Failed to initialize report governance");
  }
  return response.json() as Promise<ReportGovernance>;
}

export async function getReportGovernance(snapshotId: string): Promise<ReportGovernance> {
  const response = await fetch(`${API_BASE}/reports/snapshots/${snapshotId}/governance`);
  if (!response.ok) {
    throw new Error("Failed to load report governance");
  }
  return response.json() as Promise<ReportGovernance>;
}

export async function setReportApproval(
  snapshotId: string,
  state: string,
  reviewer = "local-reviewer",
  reviewNote?: string,
): Promise<ReportGovernance> {
  const params = new URLSearchParams({
    state,
    reviewer,
  });

  if (reviewNote) {
    params.set("review_note", reviewNote);
  }

  const response = await fetch(
    `${API_BASE}/reports/snapshots/${snapshotId}/approval?${params.toString()}`,
    { method: "POST" },
  );

  if (!response.ok) {
    throw new Error("Failed to update approval state");
  }

  return response.json() as Promise<ReportGovernance>;
}

export async function getReportControlPlane(
  snapshotId: string,
  role = "viewer",
): Promise<ReportControlPlane> {
  const response = await fetch(
    `${API_BASE}/reports/snapshots/${snapshotId}/control-plane?role=${encodeURIComponent(role)}`,
  );
  if (!response.ok) {
    throw new Error("Failed to load report control plane");
  }
  return response.json() as Promise<ReportControlPlane>;
}

export async function releaseReportSnapshot(
  snapshotId: string,
  role = "manager",
  actor = "local-manager",
  channel = "internal",
  note?: string,
): Promise<ReportControlPlane> {
  const params = new URLSearchParams({
    role,
    actor,
    channel,
  });

  if (note) {
    params.set("note", note);
  }

  const response = await fetch(
    `${API_BASE}/reports/snapshots/${snapshotId}/release?${params.toString()}`,
    { method: "POST" },
  );

  if (!response.ok) {
    throw new Error("Failed to release report snapshot");
  }

  return response.json() as Promise<ReportControlPlane>;
}

export async function requestReportOverride(
  snapshotId: string,
  requestedAction: string,
  reason: string,
  role = "manager",
  actor = "local-manager",
  policyCode?: string,
  approved = false,
): Promise<ReportControlPlane> {
  const params = new URLSearchParams({
    role,
    actor,
    requested_action: requestedAction,
    reason,
  });

  if (policyCode) {
    params.set("policy_code", policyCode);
  }
  if (approved) {
    params.set("approved", "true");
  }

  const response = await fetch(
    `${API_BASE}/reports/snapshots/${snapshotId}/override?${params.toString()}`,
    { method: "POST" },
  );

  if (!response.ok) {
    throw new Error("Failed to request report override");
  }

  return response.json() as Promise<ReportControlPlane>;
}

export async function getReportDeliveryPlane(snapshotId: string): Promise<ReportDeliveryPlane> {
  const response = await fetch(`${API_BASE}/reports/snapshots/${snapshotId}/delivery-plane`);
  if (!response.ok) {
    throw new Error("Failed to load report delivery plane");
  }
  return response.json() as Promise<ReportDeliveryPlane>;
}

export async function deliverReportSnapshot(
  snapshotId: string,
  channelCodes: string[],
  groupCodes: string[],
): Promise<ReportDeliveryPlane> {
  const params = new URLSearchParams({
    channel_codes: channelCodes.join(","),
    group_codes: groupCodes.join(","),
  });

  const response = await fetch(
    `${API_BASE}/reports/snapshots/${snapshotId}/deliver?${params.toString()}`,
    { method: "POST" },
  );

  if (!response.ok) {
    throw new Error("Failed to deliver report snapshot");
  }

  return response.json() as Promise<ReportDeliveryPlane>;
}

export async function getReportOutboundPlane(snapshotId: string): Promise<ReportOutboundPlane> {
  const response = await fetch(`${API_BASE}/reports/snapshots/${snapshotId}/outbound-plane`);
  if (!response.ok) {
    throw new Error("Failed to load outbound plane");
  }
  return response.json() as Promise<ReportOutboundPlane>;
}

export async function queueReportEmail(snapshotId: string, groupCode: string): Promise<ReportOutboundPlane> {
  const response = await fetch(
    `${API_BASE}/reports/snapshots/${snapshotId}/queue-email?group_code=${encodeURIComponent(groupCode)}`,
    { method: "POST" },
  );
  if (!response.ok) {
    throw new Error("Failed to queue report email");
  }
  return response.json() as Promise<ReportOutboundPlane>;
}

export async function publishReportToPortal(snapshotId: string): Promise<ReportOutboundPlane> {
  const response = await fetch(
    `${API_BASE}/reports/snapshots/${snapshotId}/publish-portal`,
    { method: "POST" },
  );
  if (!response.ok) {
    throw new Error("Failed to publish report to portal");
  }
  return response.json() as Promise<ReportOutboundPlane>;
}

export async function getReportOutboundMetrics(snapshotId: string): Promise<{ metrics: ReportDeliveryMetrics; executions: ReportDeliveryExecution[] }> {
  const response = await fetch(`${API_BASE}/reports/snapshots/${snapshotId}/outbound-metrics`);
  if (!response.ok) {
    throw new Error("Failed to load outbound metrics");
  }
  return response.json() as Promise<{ metrics: ReportDeliveryMetrics; executions: ReportDeliveryExecution[] }>;
}

export async function getRuntimeHealth(): Promise<RuntimeHealth> {
  const response = await fetch(`${API_BASE}/health/ready`);
  if (!response.ok) {
    throw new Error("Failed to load runtime health");
  }
  return response.json() as Promise<RuntimeHealth>;
}

export async function getDeploymentReadiness(): Promise<DeploymentReadiness> {
  const response = await fetch(`${API_BASE}/health/deployment-readiness`);
  if (!response.ok) {
    throw new Error("Failed to load deployment readiness");
  }
  return response.json() as Promise<DeploymentReadiness>;
}

export async function getPromotionGate(): Promise<PromotionGate> {
  const response = await fetch(`${API_BASE}/health/promotion-gate`);
  if (!response.ok) {
    throw new Error("Failed to load promotion gate");
  }
  return response.json() as Promise<PromotionGate>;
}

export async function getDeploymentRehearsal(): Promise<DeploymentRehearsal> {
  const response = await fetch(`${API_BASE}/health/rehearsal`);
  if (!response.ok) {
    throw new Error("Failed to load deployment rehearsal");
  }
  return response.json() as Promise<DeploymentRehearsal>;
}

export async function getRolloutRehearsal(): Promise<RolloutRehearsal> {
  const response = await fetch(`${API_BASE}/health/rollout-rehearsal`);
  if (!response.ok) {
    throw new Error("Failed to load rollout rehearsal");
  }
  return response.json() as Promise<RolloutRehearsal>;
}

export async function getLiveRolloutProof(): Promise<LiveRolloutProof> {
  const response = await fetch(`${API_BASE}/health/live-rollout`);
  if (!response.ok) {
    throw new Error("Failed to load live rollout proof");
  }
  return response.json() as Promise<LiveRolloutProof>;
}

export async function getProductionVerification(): Promise<ProductionVerification> {
  const response = await fetch(`${API_BASE}/health/verification`);
  if (!response.ok) {
    throw new Error("Failed to load production verification");
  }
  return response.json() as Promise<ProductionVerification>;
}

export async function getObservabilityVerification(): Promise<ObservabilityVerification> {
  const response = await fetch(`${API_BASE}/health/observability`);
  if (!response.ok) {
    throw new Error("Failed to load observability verification");
  }
  return response.json() as Promise<ObservabilityVerification>;
}

export async function getSelfHealingReport(): Promise<SelfHealingReport> {
  const response = await fetch(`${API_BASE}/health/self-healing`);
  if (!response.ok) {
    throw new Error("Failed to load self-healing report");
  }
  return response.json() as Promise<SelfHealingReport>;
}

export async function getDeadLetters(): Promise<DeadLetterRecord[]> {
  const response = await fetch(`${API_BASE}/reports/dead-letters`);
  if (!response.ok) {
    throw new Error("Failed to load dead letters");
  }
  return response.json() as Promise<DeadLetterRecord[]>;
}

export async function applyOutboundRecoveryAction(
  outboundJobId: string,
  actionType: string,
): Promise<{ job_id: string; state: string; recovery_action_id: string }> {
  const response = await fetch(
    `${API_BASE}/reports/outbound-jobs/${outboundJobId}/recovery?action_type=${encodeURIComponent(actionType)}`,
    { method: "POST" },
  );
  if (!response.ok) {
    throw new Error("Failed to apply recovery action");
  }
  return response.json() as Promise<{ job_id: string; state: string; recovery_action_id: string }>;
}

export async function getScalePlane(): Promise<ScalePlane> {
  const response = await fetch(`${API_BASE}/reports/scale-plane`);
  if (!response.ok) {
    throw new Error("Failed to load scale plane");
  }
  return response.json() as Promise<ScalePlane>;
}

export async function enqueueAnalyticsJob(): Promise<{ job_id: string }> {
  const response = await fetch(`${API_BASE}/analytics/run`, { method: "POST" });
  if (!response.ok) {
    throw new Error("Failed to enqueue analytics job");
  }
  return response.json() as Promise<{ job_id: string }>;
}

export async function getAnalyticsJobStatus(jobId: string): Promise<AnalyticsJobStatus> {
  const response = await fetch(`${API_BASE}/analytics/jobs/${jobId}`);
  if (!response.ok) {
    throw new Error("Failed to load analytics job status");
  }
  return response.json() as Promise<AnalyticsJobStatus>;
}

export async function sendReportEmail(jobId: string, recipients: string[]): Promise<{ job_id: string; state: string; retry_count: number; next_retry_at: string | null }> {
  const response = await fetch(
    `${API_BASE}/reports/outbound-jobs/${jobId}/send-email?recipients=${encodeURIComponent(recipients.join(","))}`,
    { method: "POST" },
  );

  if (!response.ok) {
    throw new Error("Failed to send report email");
  }

  return response.json() as Promise<{ job_id: string; state: string; retry_count: number; next_retry_at: string | null }>;
}

export async function getAutonomyDashboard(): Promise<AutonomyDashboard> {
  const response = await fetch(`${API_BASE}/autonomy/decisions`);
  if (!response.ok) {
    throw new Error("Failed to load autonomy dashboard");
  }
  return response.json() as Promise<AutonomyDashboard>;
}

export async function runAutonomyCycle(): Promise<AutonomyDashboard> {
  const response = await fetch(`${API_BASE}/autonomy/cycle`, { method: "POST" });
  if (!response.ok) {
    throw new Error("Failed to run autonomy cycle");
  }
  return response.json() as Promise<AutonomyDashboard>;
}

export async function getAutonomyHistory(): Promise<AutonomyHistory> {
  const response = await fetch(`${API_BASE}/autonomy/history`);
  if (!response.ok) {
    throw new Error("Failed to load autonomy history");
  }
  return response.json() as Promise<AutonomyHistory>;
}

export async function getAutonomyShadowStatus(limit = 50): Promise<AutonomyShadowStatus> {
  const response = await fetch(`${API_BASE}/autonomy/shadow/status?limit=${encodeURIComponent(String(limit))}`);
  if (!response.ok) {
    throw new Error("Failed to load autonomy shadow status");
  }
  return response.json() as Promise<AutonomyShadowStatus>;
}

export async function runAnalysis(payload: ActionCenterAnalysisRequest): Promise<ActionCenterAnalysis> {
  const response = await fetch(`${API_BASE}/analysis/run`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!response.ok) {
    throw new Error("Failed to run analysis");
  }
  return response.json() as Promise<ActionCenterAnalysis>;
}

export async function executeAgentAction(payload: AgentExecutionRequest): Promise<AgentExecutionResult> {
  const response = await fetch(`${API_BASE}/agent/execute`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!response.ok) {
    throw new Error("Failed to execute agent action");
  }
  return response.json() as Promise<AgentExecutionResult>;
}

export async function requestAgentRollback(payload: AgentRollbackRequest): Promise<AgentRollbackResult> {
  const response = await fetch(`${API_BASE}/agent/rollback`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!response.ok) {
    throw new Error("Failed to request agent rollback");
  }
  return response.json() as Promise<AgentRollbackResult>;
}

export async function runAlertFlow(payload: AlertFlowRequest): Promise<AlertFlowResult> {
  const response = await fetch(`${API_BASE}/webhooks/alert-flow`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!response.ok) {
    throw new Error("Failed to run alert flow");
  }
  return response.json() as Promise<AlertFlowResult>;
}

export async function getAutonomyMlDashboard(): Promise<AutonomyMlDashboard> {
  const response = await fetch(`${API_BASE}/ml/dashboard`);
  if (!response.ok) {
    throw new Error("Failed to load ML dashboard");
  }
  return response.json() as Promise<AutonomyMlDashboard>;
}

export async function recomputeAutonomyMlDashboard(): Promise<AutonomyMlDashboard> {
  const response = await fetch(`${API_BASE}/ml/recompute`, { method: "POST" });
  if (!response.ok) {
    throw new Error("Failed to recompute ML dashboard");
  }
  return response.json() as Promise<AutonomyMlDashboard>;
}

export async function getAutonomyMlHistory(): Promise<AutonomyMlHistory> {
  const response = await fetch(`${API_BASE}/ml/history`);
  if (!response.ok) {
    throw new Error("Failed to load ML history");
  }
  return response.json() as Promise<AutonomyMlHistory>;
}

export async function runSimulation(payload: SimulationRunRequest): Promise<SimulationRun> {
  const response = await fetch(`${API_BASE}/simulation/run`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!response.ok) {
    throw new Error("Failed to run simulation");
  }
  return response.json() as Promise<SimulationRun>;
}

export async function runSimulationScenario(payload: SimulationRunRequest): Promise<SimulationRun> {
  const response = await fetch(`${API_BASE}/simulation/scenario`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!response.ok) {
    throw new Error("Failed to run simulation scenario");
  }
  return response.json() as Promise<SimulationRun>;
}

export async function getSimulationRun(runId: string): Promise<SimulationRun> {
  const response = await fetch(`${API_BASE}/simulation/results/${runId}`);
  if (!response.ok) {
    throw new Error("Failed to load simulation run");
  }
  return response.json() as Promise<SimulationRun>;
}

export async function testSimulationPolicy(payload: SimulationRunRequest): Promise<SimulationPolicyTest> {
  const response = await fetch(`${API_BASE}/simulation/policy-test`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!response.ok) {
    throw new Error("Failed to test simulation policy");
  }
  return response.json() as Promise<SimulationPolicyTest>;
}

export async function compareSimulationRuns(baselineId: string, policyId?: string): Promise<SimulationCompare> {
  const params = new URLSearchParams({ baseline_id: baselineId });
  if (policyId) {
    params.set("policy_id", policyId);
  }
  const response = await fetch(`${API_BASE}/simulation/compare?${params.toString()}`);
  if (!response.ok) {
    throw new Error("Failed to compare simulation runs");
  }
  return response.json() as Promise<SimulationCompare>;
}

export async function getAgentDashboard(): Promise<AgentDashboard> {
  const response = await fetch(`${API_BASE}/agents/dashboard`);
  if (!response.ok) {
    throw new Error("Failed to load agent dashboard");
  }
  return response.json() as Promise<AgentDashboard>;
}

export async function getAgentHistory(): Promise<AgentDashboard> {
  const response = await fetch(`${API_BASE}/agents/history`);
  if (!response.ok) {
    throw new Error("Failed to load agent history");
  }
  return response.json() as Promise<AgentDashboard>;
}

export async function runAgentEvent(payload: Record<string, unknown>): Promise<Record<string, unknown>> {
  const response = await fetch(`${API_BASE}/agents/event`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!response.ok) {
    throw new Error("Failed to run agent event");
  }
  return response.json() as Promise<Record<string, unknown>>;
}

export async function runAgents(): Promise<Record<string, unknown>> {
  const response = await fetch(`${API_BASE}/agents/run`, {
    method: "POST",
  });
  if (!response.ok) {
    throw new Error("Failed to run agents");
  }
  return response.json() as Promise<Record<string, unknown>>;
}

export async function pingAgents(): Promise<Record<string, unknown>> {
  const response = await fetch(`${API_BASE}/agents/heartbeat`, {
    method: "POST",
  });
  if (!response.ok) {
    throw new Error("Failed to refresh agent heartbeats");
  }
  return response.json() as Promise<Record<string, unknown>>;
}

export async function approveAutonomyAction(
  approvalId: string,
  note?: string,
): Promise<AutonomyDashboard> {
  const params = new URLSearchParams();
  if (note) {
    params.set("note", note);
  }

  const response = await fetch(
    `${API_BASE}/autonomy/approve/${approvalId}${params.toString() ? `?${params.toString()}` : ""}`,
    { method: "POST" },
  );
  if (!response.ok) {
    throw new Error("Failed to approve autonomy action");
  }
  return response.json() as Promise<AutonomyDashboard>;
}

export async function rejectAutonomyAction(
  approvalId: string,
  note?: string,
): Promise<AutonomyDashboard> {
  const params = new URLSearchParams();
  if (note) {
    params.set("note", note);
  }

  const response = await fetch(
    `${API_BASE}/autonomy/reject/${approvalId}${params.toString() ? `?${params.toString()}` : ""}`,
    { method: "POST" },
  );
  if (!response.ok) {
    throw new Error("Failed to reject autonomy action");
  }
  return response.json() as Promise<AutonomyDashboard>;
}

export async function createAnalyticsSummarySnapshot(): Promise<ReportSnapshotListItem> {
  const response = await fetch(`${API_BASE}/reports/snapshots/analytics-summary`, {
    method: "POST",
  });
  if (!response.ok) {
    throw new Error(`Failed to create snapshot: ${response.status}`);
  }
  return response.json() as Promise<ReportSnapshotListItem>;
}

export async function listReportSnapshots(): Promise<ReportSnapshotListItem[]> {
  const response = await fetch(`${API_BASE}/reports/snapshots`);
  if (!response.ok) {
    throw new Error(`Failed to load report snapshots: ${response.status}`);
  }
  return response.json() as Promise<ReportSnapshotListItem[]>;
}

export async function getReportSnapshot(snapshotId: string): Promise<ReportSnapshotRead> {
  const response = await fetch(`${API_BASE}/reports/snapshots/${snapshotId}`);
  if (!response.ok) {
    throw new Error(`Failed to load report snapshot: ${response.status}`);
  }
  return response.json() as Promise<ReportSnapshotRead>;
}

export async function getEvolutionOverview(): Promise<EvolutionOverview> {
  const response = await fetch(`${API_BASE}/evolution/overview`);
  if (!response.ok) {
    throw new Error("Failed to load evolution overview");
  }
  return response.json() as Promise<EvolutionOverview>;
}

export async function getMLOpsOverview(): Promise<MLOpsOverview> {
  const response = await fetch(`${API_BASE}/mlops/overview`);
  if (!response.ok) {
    throw new Error("Failed to load MLOps overview");
  }
  return response.json() as Promise<MLOpsOverview>;
}

export async function getMarlOverview(): Promise<MarlOverview> {
  const response = await fetch(`${API_BASE}/marl/overview`);
  if (!response.ok) {
    throw new Error("Failed to load MARL overview");
  }
  return response.json() as Promise<MarlOverview>;
}

export async function trainMarlPolicy(payload: {
  policy_name?: string;
  dataset_version?: string;
  environment?: string;
  parameters?: Record<string, unknown>;
} = {}): Promise<MarlQueuedJob> {
  const response = await fetch(`${API_BASE}/marl/train`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(payload),
  });
  if (!response.ok) {
    throw new Error("Failed to train MARL policy");
  }
  return response.json() as Promise<MarlQueuedJob>;
}

export async function runMarlShadow(payload: {
  analysis_id?: string | null;
  scenario_id?: string | null;
  policy_version_id?: string | null;
} = {}): Promise<MarlQueuedJob> {
  const response = await fetch(`${API_BASE}/marl/shadow-run`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(payload),
  });
  if (!response.ok) {
    throw new Error("Failed to run MARL shadow evaluation");
  }
  return response.json() as Promise<MarlQueuedJob>;
}

export async function runMarlRecommendations(payload: {
  analysis_id?: string | null;
  scenario_id?: string | null;
  policy_version_id?: string | null;
} = {}): Promise<MarlQueuedJob> {
  const params = new URLSearchParams();
  if (payload.analysis_id) params.set("analysis_id", payload.analysis_id);
  if (payload.scenario_id) params.set("scenario_id", payload.scenario_id);
  if (payload.policy_version_id) params.set("policy_version_id", payload.policy_version_id);
  const response = await fetch(`${API_BASE}/marl/recommendations/run?${params.toString()}`, {
    method: "POST",
  });
  if (!response.ok) {
    throw new Error("Failed to queue MARL recommendation job");
  }
  return response.json() as Promise<MarlQueuedJob>;
}

export async function getMarlRecommendations(limit = 20, status?: string | null): Promise<MarlRecommendation[]> {
  const params = new URLSearchParams({
    limit: String(limit),
  });
  if (status) {
    params.set("status", status);
  }
  const response = await fetch(`${API_BASE}/marl/recommendations?${params.toString()}`);
  if (!response.ok) {
    throw new Error("Failed to load MARL recommendations");
  }
  return response.json() as Promise<MarlRecommendation[]>;
}

export async function getMarlJobStatus(jobId: string): Promise<MarlJobStatus | { status: "not_found" }> {
  const response = await fetch(`${API_BASE}/marl/jobs/${jobId}`);
  if (!response.ok) {
    throw new Error("Failed to load MARL job status");
  }
  return response.json() as Promise<MarlJobStatus | { status: "not_found" }>;
}

export async function getLatestMarlShadowComparison(): Promise<MarlShadowComparison | null> {
  const response = await fetch(`${API_BASE}/marl/shadow/latest`);
  if (!response.ok) {
    throw new Error("Failed to load latest MARL shadow comparison");
  }
  return response.json() as Promise<MarlShadowComparison | null>;
}

export async function promoteMarlPolicy(policyVersionId: string, note?: string): Promise<{ policy_version_id: string; status: string; actor?: string | null; note?: string | null }> {
  const params = new URLSearchParams();
  if (note) {
    params.set("note", note);
  }
  const response = await fetch(
    `${API_BASE}/marl/policies/${policyVersionId}/promote${params.toString() ? `?${params.toString()}` : ""}`,
    { method: "POST" },
  );
  if (!response.ok) {
    throw new Error("Failed to promote MARL policy");
  }
  return response.json() as Promise<{ policy_version_id: string; status: string; actor?: string | null; note?: string | null }>;
}

export async function runMarlCycle(
  explorationRate = 0.1,
  mode = "shadow",
): Promise<MarlRunResult> {
  const params = new URLSearchParams({
    exploration_rate: String(explorationRate),
    mode,
  });
  const response = await fetch(`${API_BASE}/marl/run?${params.toString()}`, {
    method: "POST",
  });
  if (!response.ok) {
    throw new Error("Failed to run MARL cycle");
  }
  return response.json() as Promise<MarlRunResult>;
}

export async function approveMarlSnapshot(
  snapshotId: string,
  note?: string,
): Promise<{ snapshot_id: string; status: string; actor?: string | null; note?: string | null }> {
  const params = new URLSearchParams();
  if (note) {
    params.set("note", note);
  }
  const response = await fetch(
    `${API_BASE}/marl/snapshots/${snapshotId}/approve${params.toString() ? `?${params.toString()}` : ""}`,
    { method: "POST" },
  );
  if (!response.ok) {
    throw new Error("Failed to approve MARL snapshot");
  }
  return response.json() as Promise<{ snapshot_id: string; status: string; actor?: string | null; note?: string | null }>;
}

export async function rejectMarlSnapshot(
  snapshotId: string,
  note?: string,
): Promise<{ snapshot_id: string; status: string; actor?: string | null; note?: string | null }> {
  const params = new URLSearchParams();
  if (note) {
    params.set("note", note);
  }
  const response = await fetch(
    `${API_BASE}/marl/snapshots/${snapshotId}/reject${params.toString() ? `?${params.toString()}` : ""}`,
    { method: "POST" },
  );
  if (!response.ok) {
    throw new Error("Failed to reject MARL snapshot");
  }
  return response.json() as Promise<{ snapshot_id: string; status: string; actor?: string | null; note?: string | null }>;
}

export async function trainMLOpsModel(): Promise<Record<string, unknown>> {
  const response = await fetch(`${API_BASE}/mlops/train`, { method: "POST" });
  if (!response.ok) {
    throw new Error("Failed to train MLOps model");
  }
  return response.json() as Promise<Record<string, unknown>>;
}

export async function backtestMLOpsModel(modelId: string): Promise<MLOpsBacktest> {
  const response = await fetch(`${API_BASE}/mlops/backtest/${modelId}`);
  if (!response.ok) {
    throw new Error("Failed to backtest MLOps model");
  }
  return response.json() as Promise<MLOpsBacktest>;
}

export async function promoteMLOpsModel(modelId: string): Promise<MLOpsPromotion> {
  const response = await fetch(`${API_BASE}/mlops/promote/${modelId}`, { method: "POST" });
  if (!response.ok) {
    throw new Error("Failed to promote MLOps model");
  }
  return response.json() as Promise<MLOpsPromotion>;
}

export async function approveMLOpsPromotion(approvalId: string): Promise<MLOpsPromotion> {
  const response = await fetch(`${API_BASE}/mlops/approve/${approvalId}`, { method: "POST" });
  if (!response.ok) {
    throw new Error("Failed to approve MLOps promotion");
  }
  return response.json() as Promise<MLOpsPromotion>;
}

export async function rejectMLOpsPromotion(approvalId: string): Promise<MLOpsPromotion> {
  const response = await fetch(`${API_BASE}/mlops/reject/${approvalId}`, { method: "POST" });
  if (!response.ok) {
    throw new Error("Failed to reject MLOps promotion");
  }
  return response.json() as Promise<MLOpsPromotion>;
}

export async function rollbackMLOpsModel(): Promise<MLOpsRollback> {
  const response = await fetch(`${API_BASE}/mlops/rollback`, { method: "POST" });
  if (!response.ok) {
    throw new Error("Failed to roll back MLOps model");
  }
  return response.json() as Promise<MLOpsRollback>;
}

export async function getMLOpsLineage(modelId: string): Promise<MLOpsLineage> {
  const response = await fetch(`${API_BASE}/mlops/lineage/${modelId}`);
  if (!response.ok) {
    throw new Error("Failed to load MLOps lineage");
  }
  return response.json() as Promise<MLOpsLineage>;
}

export async function evaluateEvolution(
  payload: EvolutionEvaluateRequest,
): Promise<EvolutionOverview> {
  const response = await fetch(`${API_BASE}/evolution/evaluate`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!response.ok) {
    throw new Error("Failed to evaluate evolution strategies");
  }
  return response.json() as Promise<EvolutionOverview>;
}

export async function approveEvolutionSuggestion(
  suggestionId: string,
  actor = "local-admin",
  note?: string,
): Promise<{ id: string; status: string }> {
  const params = new URLSearchParams({ actor });
  if (note) {
    params.set("note", note);
  }

  const response = await fetch(
    `${API_BASE}/evolution/suggestions/${suggestionId}/approve?${params.toString()}`,
    { method: "POST" },
  );
  if (!response.ok) {
    throw new Error("Failed to approve evolution suggestion");
  }
  return response.json() as Promise<{ id: string; status: string }>;
}

export async function rejectEvolutionSuggestion(
  suggestionId: string,
  actor = "local-admin",
  note?: string,
): Promise<{ id: string; status: string }> {
  const params = new URLSearchParams({ actor });
  if (note) {
    params.set("note", note);
  }

  const response = await fetch(
    `${API_BASE}/evolution/suggestions/${suggestionId}/reject?${params.toString()}`,
    { method: "POST" },
  );
  if (!response.ok) {
    throw new Error("Failed to reject evolution suggestion");
  }
  return response.json() as Promise<{ id: string; status: string }>;
}

export async function getEvolutionKillSwitch(): Promise<EvolutionKillSwitch> {
  const response = await fetch(`${API_BASE}/evolution/kill-switch`, { method: "POST" });
  if (!response.ok) {
    throw new Error("Failed to evaluate evolution kill switch");
  }
  return response.json() as Promise<EvolutionKillSwitch>;
}
