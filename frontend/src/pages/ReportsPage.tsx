import { lazy, Suspense, useCallback, useEffect, useMemo, useState } from "react";
import {
  applyOutboundRecoveryAction,
  getAutonomyMlDashboard,
  getAutonomyMlHistory,
  approveAutonomyAction,
  createReportPackSnapshot,
  deliverReportSnapshot,
  getAgentDashboard,
  getAutonomyDashboard,
  getAutonomyHistory,
  getAutonomyShadowStatus,
  approveMarlSnapshot,
  getLatestMarlShadowComparison,
  getMarlJobStatus,
  getMarlOverview,
  getMarlRecommendations,
  enqueueAnalyticsJob,
  getDeadLetters,
  getAnalyticsJobStatus,
  getDeploymentReadiness,
  getDeploymentRehearsal,
  getLiveRolloutProof,
  getObservabilityVerification,
  getSelfHealingReport,
  getPromotionGate,
  getProductionVerification,
  getRolloutRehearsal,
  getReportDeliveryPlane,
  getReportOutboundMetrics,
  getReportOutboundPlane,
  getRuntimeHealth,
  getPrintPack,
  getReportControlPlane,
  getReportGovernance,
  getReportPreview,
  initReportGovernance,
  releaseReportSnapshot,
  requestReportOverride,
  publishReportToPortal,
  recomputeAutonomyMlDashboard,
  pingAgents,
  rejectAutonomyAction,
  rejectMarlSnapshot,
  queueReportEmail,
  promoteMarlPolicy,
  runAgents,
  runAutonomyCycle,
  runMarlCycle,
  runMarlShadow,
  trainMarlPolicy,
  sendReportEmail,
  setReportApproval,
} from "../api/reports";
import { getCurrentTenant, getTenantSummary } from "../api/tenants";
import DistributionStateCard from "../components/reports/DistributionStateCard";
import LearningLoopRibbon from "../components/shared/LearningLoopRibbon";
import GovernanceStatusBanner from "../components/reports/GovernanceStatusBanner";
import PrintReportLayout from "../components/reports/PrintReportLayout";
import PolicyStatusBanner from "../components/reports/PolicyStatusBanner";
import ProviderStatusCard from "../components/reports/ProviderStatusCard";
import ReleaseControlBar from "../components/reports/ReleaseControlBar";
import RoleActionPanel from "../components/reports/RoleActionPanel";
import ReleaseEvidencePanel from "../features/reports/ReleaseEvidencePanel";
import WorkflowGuide from "../components/shared/WorkflowGuide";
import { buildLiveReleaseReportArtifact, validateReleaseReportArtifact } from "../lib/reportEvidence";
import type {
  AutonomyDashboard,
  AutonomyHistory,
  AutonomyShadowStatus,
  AutonomyMlDashboard,
  AutonomyMlHistory,
  AgentDashboard,
  DeadLetterRecord,
  AnalyticsJobStatus,
  MarlOverview,
  MarlRecommendation,
  MarlShadowComparison,
  MarlRunResult,
  ReportControlPlane,
  ReportDeliveryPlane,
  ReportGovernance,
  ReportOutboundPlane,
  ReportPack,
  DeploymentReadiness,
  DeploymentRehearsal,
  LiveRolloutProof,
  ObservabilityVerification,
  SelfHealingReport,
  PromotionGate,
  ProductionVerification,
  RolloutRehearsal,
  RuntimeHealth,
} from "../types/report";
import type { TenantRead, TenantSummary } from "../types/tenant";
import "../styles/print.css";
import { isAutonomyRuntimeEvent, useRuntimeEvents } from "../hooks/useRuntimeEvents";
const ReportsOperationsSection = lazy(() => import("../components/reports/ReportsOperationsSection"));
const ReportsIntelligenceSection = lazy(() => import("../components/reports/ReportsIntelligenceSection"));
const ReportsGovernanceSection = lazy(() => import("../components/reports/ReportsGovernanceSection"));
const ReportsDeliverySection = lazy(() => import("../components/reports/ReportsDeliverySection"));
const ReportsPreviewSection = lazy(() => import("../components/reports/ReportsPreviewSection"));

export default function ReportsPage() {
  const [preset, setPreset] = useState("7d");
  const [printMode, setPrintMode] = useState(false);
  const [role, setRole] = useState("manager");
  const [currentTenant, setCurrentTenant] = useState<TenantRead | null>(null);
  const [tenantSummary, setTenantSummary] = useState<TenantSummary | null>(null);
  const [tenantError, setTenantError] = useState<string | null>(null);
  const [data, setData] = useState<ReportPack | null>(null);
  const [activeSnapshotId, setActiveSnapshotId] = useState<string | null>(null);
  const [governanceReady, setGovernanceReady] = useState(false);
  const [governance, setGovernance] = useState<ReportGovernance | null>(null);
  const [controlPlane, setControlPlane] = useState<ReportControlPlane | null>(null);
  const [controlPlaneError, setControlPlaneError] = useState<string | null>(null);
  const [deliveryPlane, setDeliveryPlane] = useState<ReportDeliveryPlane | null>(null);
  const [deliveryPlaneError, setDeliveryPlaneError] = useState<string | null>(null);
  const [outboundPlane, setOutboundPlane] = useState<ReportOutboundPlane | null>(null);
  const [outboundPlaneError, setOutboundPlaneError] = useState<string | null>(null);
  const [runtimeHealth, setRuntimeHealth] = useState<RuntimeHealth | null>(null);
  const [deadLetters, setDeadLetters] = useState<DeadLetterRecord[]>([]);
  const [deploymentReadiness, setDeploymentReadiness] = useState<DeploymentReadiness | null>(null);
  const [deploymentRehearsal, setDeploymentRehearsal] = useState<DeploymentRehearsal | null>(null);
  const [liveRolloutProof, setLiveRolloutProof] = useState<LiveRolloutProof | null>(null);
  const [observabilityVerification, setObservabilityVerification] = useState<ObservabilityVerification | null>(null);
  const [selfHealingReport, setSelfHealingReport] = useState<SelfHealingReport | null>(null);
  const [promotionGate, setPromotionGate] = useState<PromotionGate | null>(null);
  const [productionVerification, setProductionVerification] = useState<ProductionVerification | null>(null);
  const [rolloutRehearsal, setRolloutRehearsal] = useState<RolloutRehearsal | null>(null);
  const [runtimeError, setRuntimeError] = useState<string | null>(null);
  const [selectedRecoveryJobId, setSelectedRecoveryJobId] = useState<string | null>(null);
  const [autonomyDashboard, setAutonomyDashboard] = useState<AutonomyDashboard | null>(null);
  const [autonomyHistory, setAutonomyHistory] = useState<AutonomyHistory | null>(null);
  const [autonomyShadowStatus, setAutonomyShadowStatus] = useState<AutonomyShadowStatus | null>(null);
  const [autonomyError, setAutonomyError] = useState<string | null>(null);
  const [autonomyLiveEvent, setAutonomyLiveEvent] = useState<string | null>(null);
  const [autonomyLiveAlert, setAutonomyLiveAlert] = useState<string | null>(null);
  const [selectedAutonomyApprovalId, setSelectedAutonomyApprovalId] = useState<string | null>(null);
  const [mlDashboard, setMlDashboard] = useState<AutonomyMlDashboard | null>(null);
  const [mlHistory, setMlHistory] = useState<AutonomyMlHistory | null>(null);
  const [mlError, setMlError] = useState<string | null>(null);
  const [marlOverview, setMarlOverview] = useState<MarlOverview | null>(null);
  const [marlRunResult, setMarlRunResult] = useState<MarlRunResult | null>(null);
  const [marlRecommendations, setMarlRecommendations] = useState<MarlRecommendation[]>([]);
  const [marlShadowComparison, setMarlShadowComparison] = useState<MarlShadowComparison | null>(null);
  const [marlError, setMarlError] = useState<string | null>(null);
  const [selectedMarlSnapshotId, setSelectedMarlSnapshotId] = useState<string | null>(null);
  const [selectedMarlCandidateKey, setSelectedMarlCandidateKey] = useState<string | null>(null);
  const [agentDashboard, setAgentDashboard] = useState<AgentDashboard | null>(null);
  const [agentError, setAgentError] = useState<string | null>(null);
  const [analyticsJobId, setAnalyticsJobId] = useState<string | null>(null);
  const [analyticsJobStatus, setAnalyticsJobStatus] = useState<AnalyticsJobStatus | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const learningLoopNote = data
    ? `Today the report deck learned from ${data.learning_summary.action_feedback.action_count} action outcomes and ${data.learning_summary.forecast_feedback.run_count} predictive runs.`
    : null;

  const releaseEvidence = useMemo(() => {
    const artifact = buildLiveReleaseReportArtifact({
      environment: "live",
      namespace: currentTenant?.tenant_id ?? "n/a",
      image_tag: data?.title ?? "n/a",
      reports_ui_url: window.location.href,
      deployment_readiness: deploymentReadiness,
      deployment_rehearsal: deploymentRehearsal,
      rollout_rehearsal: rolloutRehearsal,
      live_rollout_proof: liveRolloutProof,
      observability_verification: observabilityVerification,
      promotion_gate: promotionGate,
      production_verification: productionVerification,
      runtime_health: runtimeHealth,
      self_healing: selfHealingReport,
      security_notes: tenantError ?? null,
      final_decision: promotionGate?.release_gate_decision ?? null,
    });
    return validateReleaseReportArtifact(artifact);
  }, [
    currentTenant?.tenant_id,
    data?.title,
    deploymentReadiness,
    deploymentRehearsal,
    liveRolloutProof,
    observabilityVerification,
    promotionGate,
    productionVerification,
    rolloutRehearsal,
    runtimeHealth,
    selfHealingReport,
    tenantError,
  ]);

  function handlePrint() {
    window.print();
  }

  async function waitForMarlJob(jobId: string) {
    for (let attempt = 0; attempt < 30; attempt += 1) {
      const status = await getMarlJobStatus(jobId);
      if ("status" in status && status.status === "not_found") {
        throw new Error("MARL job not found");
      }
      if ("status" in status && status.status === "failed") {
        throw new Error(status.error_message || "MARL job failed");
      }
      if ("status" in status && status.status === "completed") {
        return status;
      }
      await new Promise((resolve) => setTimeout(resolve, 1000));
    }
    throw new Error("Timed out waiting for MARL job completion");
  }

  async function refreshControlPlane(snapshotId?: string | null) {
    const targetSnapshotId = snapshotId ?? activeSnapshotId;
    if (!targetSnapshotId) {
      setControlPlane(null);
      setControlPlaneError(null);
      return;
    }

    try {
      const result = await getReportControlPlane(targetSnapshotId, role);
      setControlPlane(result);
      setControlPlaneError(null);
    } catch (err) {
      setControlPlane(null);
      setControlPlaneError(err instanceof Error ? err.message : "Failed to load control plane");
    }
  }

  async function refreshDeliveryPlane(snapshotId?: string | null) {
    const targetSnapshotId = snapshotId ?? activeSnapshotId;
    if (!targetSnapshotId) {
      setDeliveryPlane(null);
      setDeliveryPlaneError(null);
      return;
    }

    try {
      const result = await getReportDeliveryPlane(targetSnapshotId);
      setDeliveryPlane(result);
      setDeliveryPlaneError(null);
    } catch (err) {
      setDeliveryPlane(null);
      setDeliveryPlaneError(err instanceof Error ? err.message : "Failed to load delivery plane");
    }
  }

  async function refreshOutboundPlane(snapshotId?: string | null) {
    const targetSnapshotId = snapshotId ?? activeSnapshotId;
    if (!targetSnapshotId) {
      setOutboundPlane(null);
      setOutboundPlaneError(null);
      return;
    }

    try {
      const result = await getReportOutboundPlane(targetSnapshotId);
      setOutboundPlane(result);
      setOutboundPlaneError(null);
    } catch (err) {
      setOutboundPlane(null);
      setOutboundPlaneError(err instanceof Error ? err.message : "Failed to load outbound plane");
    }
  }

  useEffect(() => {
    async function load() {
      try {
        setLoading(true);
        setActiveSnapshotId(null);
        setGovernanceReady(false);
        setGovernance(null);
        setControlPlane(null);
        setControlPlaneError(null);
        setDeliveryPlane(null);
        setDeliveryPlaneError(null);
        setOutboundPlane(null);
        setOutboundPlaneError(null);
        setRuntimeHealth(null);
        setDeadLetters([]);
        setDeploymentReadiness(null);
        setDeploymentRehearsal(null);
        setLiveRolloutProof(null);
        setObservabilityVerification(null);
        setSelfHealingReport(null);
        setPromotionGate(null);
        setProductionVerification(null);
        setRolloutRehearsal(null);
        setRuntimeError(null);
        setSelectedRecoveryJobId(null);
        setAutonomyDashboard(null);
        setAutonomyHistory(null);
        setAutonomyShadowStatus(null);
        setAutonomyError(null);
        setSelectedAutonomyApprovalId(null);
        setMlDashboard(null);
        setMlHistory(null);
        setMlError(null);
        setMarlOverview(null);
        setMarlError(null);
        setSelectedMarlSnapshotId(null);
        setAgentDashboard(null);
        setAgentError(null);
        setAnalyticsJobId(null);
        setAnalyticsJobStatus(null);
        try {
          const tenant = await getCurrentTenant();
          setCurrentTenant(tenant);
          setTenantSummary(await getTenantSummary(tenant.tenant_id));
          setTenantError(null);
        } catch (err) {
          setCurrentTenant(null);
          setTenantSummary(null);
          setTenantError(err instanceof Error ? err.message : "Failed to load tenant context");
        }
        const result = printMode ? await getPrintPack(preset) : await getReportPreview(preset);
        setData(result);
        setError(null);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Failed to load report");
      } finally {
        setLoading(false);
      }
    }

    void load();
  }, [preset, printMode]);

  useEffect(() => {
    if (!activeSnapshotId || !governanceReady) {
      return;
    }

    void refreshControlPlane(activeSnapshotId);
  }, [role, activeSnapshotId, governanceReady]);

  async function handleSaveSnapshot() {
    try {
      if (!data) return;
      const snapshot = await createReportPackSnapshot(preset);
      setActiveSnapshotId(snapshot.id);
      setGovernanceReady(false);
      setControlPlane(null);
      setControlPlaneError(null);
      const initialized = await initReportGovernance(snapshot.id);
      setGovernance(initialized);
      setGovernanceReady(true);
      await refreshControlPlane(snapshot.id);
      await refreshDeliveryPlane(snapshot.id);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to save snapshot");
    }
  }

  async function handleLoadGovernance() {
    if (!activeSnapshotId) return;
    try {
      const result = await getReportGovernance(activeSnapshotId);
      setGovernance(result);
      setGovernanceReady(true);
      await refreshControlPlane(activeSnapshotId);
      await refreshDeliveryPlane(activeSnapshotId);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load governance");
    }
  }

  async function handleApprove() {
    if (!activeSnapshotId) return;
    try {
      const result = await setReportApproval(
        activeSnapshotId,
        "approved",
        "local-reviewer",
        "Approved for controlled release.",
      );
      setGovernance(result);
      setGovernanceReady(true);
      await refreshControlPlane(activeSnapshotId);
      await refreshDeliveryPlane(activeSnapshotId);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to approve report");
    }
  }

  async function handleReject() {
    if (!activeSnapshotId) return;
    try {
      const result = await setReportApproval(
        activeSnapshotId,
        "rejected",
        "local-reviewer",
        "Rejected pending data-quality review.",
      );
      setGovernance(result);
      setGovernanceReady(true);
      await refreshControlPlane(activeSnapshotId);
      await refreshDeliveryPlane(activeSnapshotId);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to reject report");
    }
  }

  async function handleRelease() {
    if (!activeSnapshotId) return;
    try {
      const result = await releaseReportSnapshot(activeSnapshotId, role, "local-manager", "internal");
      setControlPlane(result);
      if (result.distribution?.state === "released") {
        await refreshOutboundPlane(activeSnapshotId);
      } else {
        setOutboundPlane(null);
        setOutboundPlaneError(null);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to release report");
    }
  }

  async function handleRequestOverride() {
    if (!activeSnapshotId) return;
    try {
      const result = await requestReportOverride(
        activeSnapshotId,
        "release",
        "Requesting controlled release despite current policy restriction.",
        role,
        role === "admin" ? "local-admin" : "local-manager",
        undefined,
        role === "admin",
      );
      setControlPlane(result);
      if (result.distribution?.state === "released") {
        await refreshOutboundPlane(activeSnapshotId);
      } else {
        setOutboundPlane(null);
        setOutboundPlaneError(null);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to request override");
    }
  }

  async function handleLoadDeliveryPlane() {
    if (!activeSnapshotId) return;
    try {
      await refreshDeliveryPlane(activeSnapshotId);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load delivery plane");
    }
  }

  async function handleDeliver() {
    if (!activeSnapshotId) return;
    try {
      const result = await deliverReportSnapshot(
        activeSnapshotId,
        ["internal_portal", "management_briefing"],
        ["ops_team", "platform_leadership"],
      );
      setDeliveryPlane(result);
      setDeliveryPlaneError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to deliver report snapshot");
    }
  }

  async function handleLoadOutboundPlane() {
    if (!activeSnapshotId) return;
    try {
      await refreshOutboundPlane(activeSnapshotId);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load outbound plane");
    }
  }

  async function handleLoadOutboundMetrics() {
    if (!activeSnapshotId) return;
    try {
      const result = await getReportOutboundMetrics(activeSnapshotId);
      setOutboundPlane((current) =>
        current
          ? { ...current, ...result }
          : { outbound_jobs: [], publish_records: [], templates: [], summary: [], ...result }
      );
      setOutboundPlaneError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load outbound metrics");
    }
  }

  async function handleLoadRuntimeOps() {
    try {
      const [health, dlq, readiness, rehearsal, rollout, liveRollout, observability, selfHealing, promotionGateResult, verification] = await Promise.all([
        getRuntimeHealth(),
        getDeadLetters(),
        getDeploymentReadiness(),
        getDeploymentRehearsal(),
        getRolloutRehearsal(),
        getLiveRolloutProof(),
        getObservabilityVerification(),
        getSelfHealingReport(),
        getPromotionGate(),
        getProductionVerification(),
      ]);

      setRuntimeHealth(health);
      setDeadLetters(dlq);
      setDeploymentReadiness(readiness);
      setDeploymentRehearsal(rehearsal);
      setRolloutRehearsal(rollout);
      setLiveRolloutProof(liveRollout);
      setObservabilityVerification(observability);
      setSelfHealingReport(selfHealing);
      setPromotionGate(promotionGateResult);
      setProductionVerification(verification);
      setSelectedRecoveryJobId(dlq[0]?.outbound_job_id ?? null);
      setRuntimeError(null);
    } catch (err) {
      setRuntimeError(err instanceof Error ? err.message : "Failed to load runtime operations");
    }
  }

  const handleLoadAutonomy = useCallback(async () => {
    try {
      const [dashboard, history, shadowStatus] = await Promise.all([
        getAutonomyDashboard(),
        getAutonomyHistory(),
        getAutonomyShadowStatus(),
      ]);
      setAutonomyDashboard(dashboard);
      setAutonomyHistory(history);
      setAutonomyShadowStatus(shadowStatus);
      setSelectedAutonomyApprovalId(history.approvals.find((item) => item.status === "pending")?.id ?? null);
      setAutonomyError(null);
    } catch (err) {
      setAutonomyError(err instanceof Error ? err.message : "Failed to load autonomy dashboard");
    }
  }, []);

  useRuntimeEvents(
    useCallback(
      (event) => {
        if (!isAutonomyRuntimeEvent(event.event_type)) return;
        const eventLabel = event.event_type ?? "runtime event";
        setAutonomyLiveEvent(eventLabel);
        setAutonomyLiveAlert(`Live update received: ${eventLabel}`);
        void handleLoadAutonomy();
      },
      [handleLoadAutonomy],
    ),
  );

  useEffect(() => {
    if (!autonomyLiveAlert) return;
    const timer = window.setTimeout(() => setAutonomyLiveAlert(null), 3500);
    return () => window.clearTimeout(timer);
  }, [autonomyLiveAlert]);

  async function handleLoadMl() {
    try {
      const [dashboard, history] = await Promise.all([getAutonomyMlDashboard(), getAutonomyMlHistory()]);
      setMlDashboard(dashboard);
      setMlHistory(history);
      setMlError(null);
    } catch (err) {
      setMlError(err instanceof Error ? err.message : "Failed to load ML insights");
    }
  }

  async function handleRecomputeMl() {
    try {
      const dashboard = await recomputeAutonomyMlDashboard();
      setMlDashboard(dashboard);
      const history = await getAutonomyMlHistory();
      setMlHistory(history);
      setMlError(null);
    } catch (err) {
      setMlError(err instanceof Error ? err.message : "Failed to recompute ML insights");
    }
  }

  async function handleLoadMarl() {
    try {
      const [overview, recommendations] = await Promise.all([getMarlOverview(), getMarlRecommendations()]);
      setMarlOverview(overview);
      setMarlRecommendations(recommendations);
      setMarlShadowComparison(null);
      setSelectedMarlSnapshotId(overview.policy.snapshot_id ?? null);
      setSelectedMarlCandidateKey(null);
      setMarlError(null);
    } catch (err) {
      setMarlError(err instanceof Error ? err.message : "Failed to load MARL overview");
    }
  }

  async function handleRunMarl() {
    try {
      const result = await runMarlCycle();
      setMarlRunResult(result);
      setSelectedMarlSnapshotId(result.policy.snapshot_id ?? null);
      const [overview, recommendations] = await Promise.all([getMarlOverview(), getMarlRecommendations()]);
      setMarlOverview(overview);
      setMarlRecommendations(recommendations);
      setSelectedMarlCandidateKey(result.selected ? `${result.selected.action}:${result.selected.target}` : null);
      setMarlShadowComparison(null);
      setMarlError(null);
    } catch (err) {
      setMarlError(err instanceof Error ? err.message : "Failed to run MARL cycle");
    }
  }

  async function handleTrainMarl() {
    try {
      const queued = await trainMarlPolicy();
      await waitForMarlJob(queued.job_id);
      setMarlError(null);
      setMarlRecommendations(await getMarlRecommendations());
      setMarlShadowComparison(await getLatestMarlShadowComparison());
      setMarlOverview(await getMarlOverview());
    } catch (err) {
      setMarlError(err instanceof Error ? err.message : "Failed to train MARL policy");
    }
  }

  async function handleRunMarlShadow() {
    try {
      const queued = await runMarlShadow();
      await waitForMarlJob(queued.job_id);
      setMarlShadowComparison(await getLatestMarlShadowComparison());
      setMarlRecommendations(await getMarlRecommendations());
      setMarlOverview(await getMarlOverview());
      setMarlError(null);
    } catch (err) {
      setMarlError(err instanceof Error ? err.message : "Failed to run MARL shadow evaluation");
    }
  }

  async function handlePromoteMarl(policyVersionId: string) {
    try {
      await promoteMarlPolicy(policyVersionId);
      setMarlOverview(await getMarlOverview());
      setMarlRecommendations(await getMarlRecommendations());
      setMarlError(null);
    } catch (err) {
      setMarlError(err instanceof Error ? err.message : "Failed to promote MARL policy");
    }
  }

  function handleSelectMarlCandidate(key: string) {
    setSelectedMarlCandidateKey(key);
  }

  async function handleApproveMarl() {
    if (!selectedMarlSnapshotId) return;
    try {
      await approveMarlSnapshot(selectedMarlSnapshotId);
      await handleLoadMarl();
    } catch (err) {
      setMarlError(err instanceof Error ? err.message : "Failed to approve MARL snapshot");
    }
  }

  async function handleRejectMarl() {
    if (!selectedMarlSnapshotId) return;
    try {
      await rejectMarlSnapshot(selectedMarlSnapshotId);
      await handleLoadMarl();
    } catch (err) {
      setMarlError(err instanceof Error ? err.message : "Failed to reject MARL snapshot");
    }
  }

  async function handleLoadAgents() {
    try {
      setAgentDashboard(await getAgentDashboard());
      setAgentError(null);
    } catch (err) {
      setAgentError(err instanceof Error ? err.message : "Failed to load agents");
    }
  }

  async function handleTriggerAgents() {
    try {
      await runAgents();
      setAgentDashboard(await getAgentDashboard());
      setAgentError(null);
    } catch (err) {
      setAgentError(err instanceof Error ? err.message : "Failed to trigger agent coordination");
    }
  }

  async function handlePingAgents() {
    try {
      await pingAgents();
      setAgentDashboard(await getAgentDashboard());
      setAgentError(null);
    } catch (err) {
      setAgentError(err instanceof Error ? err.message : "Failed to refresh agent heartbeats");
    }
  }

  async function handleRunAutonomyCycle() {
    try {
      const dashboard = await runAutonomyCycle();
      setAutonomyDashboard(dashboard);
      const history = await getAutonomyHistory();
      setAutonomyHistory(history);
      setAutonomyShadowStatus(await getAutonomyShadowStatus());
      setSelectedAutonomyApprovalId(history.approvals.find((item) => item.status === "pending")?.id ?? null);
      setAutonomyError(null);
    } catch (err) {
      setAutonomyError(err instanceof Error ? err.message : "Failed to run autonomy cycle");
    }
  }

  async function handleApproveAutonomy() {
    if (!selectedAutonomyApprovalId) return;
    try {
      const dashboard = await approveAutonomyAction(selectedAutonomyApprovalId, "Approved via control plane.");
      setAutonomyDashboard(dashboard);
      const history = await getAutonomyHistory();
      setAutonomyHistory(history);
      setAutonomyShadowStatus(await getAutonomyShadowStatus());
      setSelectedAutonomyApprovalId(history.approvals.find((item) => item.status === "pending")?.id ?? null);
      setAutonomyError(null);
    } catch (err) {
      setAutonomyError(err instanceof Error ? err.message : "Failed to approve autonomy action");
    }
  }

  async function handleRejectAutonomy() {
    if (!selectedAutonomyApprovalId) return;
    try {
      const dashboard = await rejectAutonomyAction(selectedAutonomyApprovalId, "Rejected by control plane.");
      setAutonomyDashboard(dashboard);
      const history = await getAutonomyHistory();
      setAutonomyHistory(history);
      setAutonomyShadowStatus(await getAutonomyShadowStatus());
      setSelectedAutonomyApprovalId(history.approvals.find((item) => item.status === "pending")?.id ?? null);
      setAutonomyError(null);
    } catch (err) {
      setAutonomyError(err instanceof Error ? err.message : "Failed to reject autonomy action");
    }
  }

  async function handleEnqueueAnalyticsJob() {
    try {
      const result = await enqueueAnalyticsJob();
      setAnalyticsJobId(result.job_id);
      setAnalyticsJobStatus({ status: "pending" });
      setRuntimeError(null);
    } catch (err) {
      setRuntimeError(err instanceof Error ? err.message : "Failed to enqueue analytics job");
    }
  }

  async function handleRefreshAnalyticsJobStatus() {
    if (!analyticsJobId) return;
    try {
      const status = await getAnalyticsJobStatus(analyticsJobId);
      setAnalyticsJobStatus(status);
    } catch (err) {
      setRuntimeError(err instanceof Error ? err.message : "Failed to refresh analytics job status");
    }
  }

  async function handleRecoveryAction(actionType: string) {
    if (!selectedRecoveryJobId) return;
    try {
      await applyOutboundRecoveryAction(selectedRecoveryJobId, actionType);
      const dlq = await getDeadLetters();
      setDeadLetters(dlq);
      setSelectedRecoveryJobId(dlq[0]?.outbound_job_id ?? null);
      setRuntimeError(null);
    } catch (err) {
      setRuntimeError(err instanceof Error ? err.message : "Failed to apply recovery action");
    }
  }

  async function handleQueueEmail() {
    if (!activeSnapshotId) return;
    try {
      const result = await queueReportEmail(activeSnapshotId, "platform_leadership");
      setOutboundPlane(result);
      setOutboundPlaneError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to queue outbound email");
    }
  }

  async function handlePublishPortal() {
    if (!activeSnapshotId) return;
    try {
      const result = await publishReportToPortal(activeSnapshotId);
      setOutboundPlane(result);
      setOutboundPlaneError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to publish report to portal");
    }
  }

  async function handleSendEmail(jobId: string, recipients: string[]) {
    try {
      await sendReportEmail(jobId, recipients);
      await refreshOutboundPlane(activeSnapshotId);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to send outbound email");
    }
  }

  if (loading) {
    return <div className="p-6">Loading report...</div>;
  }

  if (error) {
    return <div className="p-6 text-red-600">Failed to load report: {error}</div>;
  }

  if (!data) {
    return <div className="p-6">No report data available.</div>;
  }

  return (
    <PrintReportLayout printMode={printMode}>
      <LearningLoopRibbon note={learningLoopNote} className="no-print mb-4 flex items-center gap-3 rounded-full border border-[var(--border)] bg-[var(--surface-soft)] px-4 py-2 text-xs text-[var(--text-muted)]" />

      <Suspense fallback={<div className="rounded-2xl border bg-white p-5 text-sm text-gray-500 shadow-sm">Loading preview...</div>}>
        <ReportsPreviewSection
          data={data}
          preset={preset}
          printMode={printMode}
          currentTenantId={currentTenant?.tenant_id ?? null}
          currentTenantDisplayName={currentTenant?.display_name ?? null}
          currentTenantEnvironment={currentTenant?.environment ?? "n/a"}
          activeIncidentCount={tenantSummary?.active_incident_count ?? 0}
          allowedActionsCount={currentTenant?.config.allowed_actions.length ?? 0}
          systemsCount={currentTenant?.config.systems.length ?? 0}
          auditTrailCount={governance?.audit_trail.length ?? 0}
          traceabilityCount={deliveryPlane?.traceability_summary.length ?? 0}
          approvalCount={tenantSummary?.approval_count ?? 0}
          role={role}
          controlPlaneReleaseAllowed={controlPlane?.policy_decisions.find((item) => item.action === "release")?.allowed ?? false}
          controlPlaneOverrideAllowed={controlPlane?.allowed_actions.includes("request_override") ?? false}
          controlPlanePolicyDecisions={controlPlane?.policy_decisions.length ?? 0}
          controlPlaneState={controlPlane?.distribution?.state ?? "internal_draft"}
          onPresetChange={setPreset}
          onTogglePrintMode={() => setPrintMode((current) => !current)}
          onPrint={handlePrint}
          onSaveSnapshot={handleSaveSnapshot}
        />
      </Suspense>

      <div className="no-print space-y-6">
        <div className="rounded-2xl border border-[var(--border)] bg-[var(--surface-soft)] p-3 text-sm text-[var(--text-muted)]">
          Start with the preview, then check coordination and governance to see what the automation and publishing layers are doing.
        </div>

        <WorkflowGuide
          title="How to use Reports"
          intro="Use this page when you want the full operational and reporting picture, plus the agent coordination layer."
          steps={[
            { title: "Open the preview", detail: "Start with the report preview to see the current operational brief and summary." },
            { title: "Check coordination", detail: "Load the agent dashboard and watch heartbeats, memory, and active roles." },
            { title: "Review governance", detail: "Inspect approval, release, and delivery sections before publishing anything." },
          ]}
          links={[
            { label: "Open Command Center", to: "/" },
            { label: "Open Action Center", to: "/action-center" },
            { label: "Open Guide", to: "/guide" },
          ]}
          footer="Reports is the best place to understand what the automation and publishing layers are doing behind the scenes."
        />

        <section className="report-section rounded-2xl border bg-white p-5 shadow-sm">
          <div className="flex flex-wrap items-center gap-3">
            <label className="text-sm font-medium text-gray-600">Role</label>
            <select
              className="rounded-xl border px-3 py-2 text-sm"
              value={role}
              onChange={(event) => setRole(event.target.value)}
            >
              <option value="viewer">viewer</option>
              <option value="operator">operator</option>
              <option value="reviewer">reviewer</option>
              <option value="manager">manager</option>
              <option value="admin">admin</option>
            </select>
            <div className="text-sm text-gray-500">
              {activeSnapshotId ? `Snapshot ${activeSnapshotId}` : "No saved snapshot yet"}
            </div>
          </div>
          <div className="mt-3 text-xs uppercase tracking-wide text-gray-500">
            UI role selector mirrors the backend policy gate. Authenticated role claims remain the source of truth.
          </div>
        </section>

        <PolicyStatusBanner data={controlPlane} />
        {controlPlaneError && (
          <div className="rounded-2xl border border-amber-300 bg-amber-50 p-4 text-sm text-amber-900">
            Control-plane warning: {controlPlaneError}
          </div>
        )}

        <div className="grid grid-cols-1 gap-6 xl:grid-cols-2">
          <RoleActionPanel actions={controlPlane?.allowed_actions ?? []} />
          <DistributionStateCard
            distribution={controlPlane?.distribution ?? null}
            decisions={controlPlane?.policy_decisions ?? []}
          />
        </div>

        <ReleaseControlBar
          role={role}
          canRelease={
            (controlPlane?.allowed_actions.includes("release") ?? false) &&
            (controlPlane?.policy_decisions.find((item) => item.action === "release")?.allowed ?? false)
          }
          canRequestOverride={controlPlane?.allowed_actions.includes("request_override") ?? false}
          onRelease={handleRelease}
          onRequestOverride={handleRequestOverride}
        />

        <ReleaseEvidencePanel validation={releaseEvidence} />

        <Suspense fallback={<div className="rounded-2xl border bg-white p-5 text-sm text-gray-500 shadow-sm">Loading delivery...</div>}>
          <ReportsDeliverySection
            activeSnapshotId={activeSnapshotId}
            deliveryPlane={deliveryPlane}
            deliveryPlaneError={deliveryPlaneError}
            outboundPlane={outboundPlane}
            outboundPlaneError={outboundPlaneError}
            onLoadDeliveryPlane={handleLoadDeliveryPlane}
            onDeliver={handleDeliver}
            onLoadOutboundPlane={handleLoadOutboundPlane}
            onLoadOutboundMetrics={handleLoadOutboundMetrics}
            onQueueEmail={handleQueueEmail}
            onPublishPortal={handlePublishPortal}
            onSendEmail={handleSendEmail}
          />
        </Suspense>

        <section className="report-section rounded-2xl border bg-white p-5 shadow-sm">
          <div className="flex flex-wrap gap-3">
            <button className="rounded-xl border px-4 py-2 text-sm font-medium" onClick={handleLoadRuntimeOps}>
              Load Runtime Operations
            </button>
          </div>
        </section>

        {runtimeError && (
          <div className="rounded-2xl border border-amber-300 bg-amber-50 p-4 text-sm text-amber-900">
            Runtime warning: {runtimeError}
          </div>
        )}

        <Suspense fallback={<div className="rounded-2xl border bg-white p-5 text-sm text-gray-500 shadow-sm">Loading operations...</div>}>
          <ReportsOperationsSection
            runtimeHealth={runtimeHealth}
            deploymentReadiness={deploymentReadiness}
            deploymentRehearsal={deploymentRehearsal}
            rolloutRehearsal={rolloutRehearsal}
            liveRolloutProof={liveRolloutProof}
            observabilityVerification={observabilityVerification}
            selfHealingReport={selfHealingReport}
            promotionGate={promotionGate}
            productionVerification={productionVerification}
            deadLetters={deadLetters}
            selectedRecoveryJobId={selectedRecoveryJobId}
            analyticsJobId={analyticsJobId}
            analyticsJobStatus={analyticsJobStatus}
            onRecoveryAction={handleRecoveryAction}
            onEnqueueAnalyticsJob={handleEnqueueAnalyticsJob}
            onRefreshAnalyticsJobStatus={handleRefreshAnalyticsJobStatus}
          />
        </Suspense>

        <Suspense fallback={<div className="rounded-2xl border bg-white p-5 text-sm text-gray-500 shadow-sm">Loading intelligence...</div>}>
          <ReportsIntelligenceSection
            mlDashboard={mlDashboard}
            mlHistory={mlHistory}
            mlError={mlError}
            onLoadMl={handleLoadMl}
            onRecomputeMl={handleRecomputeMl}
            marlOverview={marlOverview}
            marlRunResult={marlRunResult}
            marlRecommendations={marlRecommendations}
            marlShadowComparison={marlShadowComparison}
            marlError={marlError}
            selectedMarlSnapshotId={selectedMarlSnapshotId}
            selectedMarlCandidateKey={selectedMarlCandidateKey}
            onSelectMarlSnapshot={setSelectedMarlSnapshotId}
            onSelectMarlCandidate={handleSelectMarlCandidate}
            onLoadMarl={handleLoadMarl}
            onRunMarl={handleRunMarl}
            onApproveMarl={handleApproveMarl}
            onRejectMarl={handleRejectMarl}
            onTrainMarl={handleTrainMarl}
            onRunMarlShadow={handleRunMarlShadow}
            onPromoteMarl={handlePromoteMarl}
            agentDashboard={agentDashboard}
            agentError={agentError}
            onLoadAgents={handleLoadAgents}
            onTriggerAgents={handleTriggerAgents}
            onPingAgents={handlePingAgents}
            autonomyDashboard={autonomyDashboard}
            autonomyHistory={autonomyHistory}
            autonomyShadowStatus={autonomyShadowStatus}
            autonomyError={autonomyError}
            autonomyLiveEvent={autonomyLiveEvent}
            autonomyLiveAlert={autonomyLiveAlert}
            selectedAutonomyApprovalId={selectedAutonomyApprovalId}
            onLoadAutonomy={handleLoadAutonomy}
            onRunAutonomyCycle={handleRunAutonomyCycle}
            onSelectAutonomyApproval={setSelectedAutonomyApprovalId}
            onApproveAutonomy={handleApproveAutonomy}
            onRejectAutonomy={handleRejectAutonomy}
          />
        </Suspense>

        <Suspense fallback={<div className="rounded-2xl border bg-white p-5 text-sm text-gray-500 shadow-sm">Loading governance...</div>}>
          <ReportsGovernanceSection
            governance={governance}
            controlPlane={controlPlane}
            activeSnapshotId={activeSnapshotId}
            onLoadGovernance={handleLoadGovernance}
            onApprove={handleApprove}
            onReject={handleReject}
          />
        </Suspense>
      </div>
    </PrintReportLayout>
  );
}
