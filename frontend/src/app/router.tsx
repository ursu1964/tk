import { lazy, Suspense, type ReactNode } from "react";
import { createHashRouter } from "react-router-dom";
import AppShell from "../components/layout/AppShell";
const CommandCenterPage = lazy(() => import("../pages/CommandCenterPage"));
const HowToUsePage = lazy(() => import("../pages/HowToUsePage"));
const ActionCenterPage = lazy(() => import("../pages/ActionCenterPage"));
const AnalyticsPage = lazy(() => import("../pages/AnalyticsPage"));
const IncidentAnalysisPage = lazy(() => import("../pages/IncidentAnalysisPage"));
const ApplicationDetailPage = lazy(() => import("../pages/ApplicationDetailPage"));
const ApplicationsPage = lazy(() => import("../pages/ApplicationsPage"));
const IncidentsPage = lazy(() => import("../pages/IncidentsPage"));
const IncidentDetailPage = lazy(() => import("../pages/IncidentDetailPage"));
const AdvisoryPage = lazy(() => import("../pages/AdvisoryPage"));
const SystemStabilityPage = lazy(() => import("../pages/SystemStabilityPage"));
const AuditReplayPage = lazy(() => import("../pages/AuditReplayPage"));
const OperatorTrainingPage = lazy(() => import("../pages/OperatorTrainingPage"));
const OperatorCertificationPage = lazy(() => import("../pages/OperatorCertificationPage"));
const OperatorWorkflowPage = lazy(() => import("../pages/OperatorWorkflowPage"));
const GoLiveGatePage = lazy(() => import("../pages/GoLiveGatePage"));
const PostGoLivePlanPage = lazy(() => import("../pages/PostGoLivePlanPage"));
const EvolutionRoadmapPage = lazy(() => import("../pages/EvolutionRoadmapPage"));
const TenantConsolePage = lazy(() => import("../pages/TenantConsolePage"));
const ReportPreviewPage = lazy(() => import("../pages/ReportPreviewPage"));
const ReportsHistoryPage = lazy(() => import("../pages/ReportsHistoryPage"));
const ReportsPage = lazy(() => import("../pages/ReportsPage"));
const ForecastingPage = lazy(() => import("../pages/ForecastingPage"));
const PredictiveRunDetailPage = lazy(() => import("../pages/PredictiveRunDetailPage"));
const TopologyPage = lazy(() => import("../pages/TopologyPage"));
const ServerDetailPage = lazy(() => import("../pages/ServerDetailPage"));
const ServersPage = lazy(() => import("../pages/ServersPage"));
const SimulationPage = lazy(() => import("../pages/SimulationPage"));
const AnalysisBuilderPage = lazy(() => import("../pages/AnalysisBuilderPage"));
const EventsPage = lazy(() => import("../pages/EventsPage"));
const RLTrainingPage = lazy(() => import("../pages/RLTrainingPage"));
const CorrelationsPage = lazy(() => import("../pages/CorrelationsPage"));
const ExperimentComparePage = lazy(() => import("../pages/ExperimentComparePage"));
const ForecastBacktestPage = lazy(() => import("../pages/ForecastBacktestPage"));
const StatisticsPage = lazy(() => import("../pages/StatisticsPage"));
const RolloutMonitorPage = lazy(() => import("../pages/RolloutMonitorPage"));

const routeFallback = (
  <div className="page-frame" style={{ color: "var(--text-muted)", fontSize: "0.95rem" }}>
    Loading page...
  </div>
);

function withAppShell(page: ReactNode) {
  return (
    <AppShell>
      <Suspense fallback={routeFallback}>{page}</Suspense>
    </AppShell>
  );
}

export const router = createHashRouter([
  {
    path: "/",
    element: withAppShell(<CommandCenterPage />),
  },
  {
    path: "/guide",
    element: withAppShell(<HowToUsePage />),
  },
  {
    path: "/incident-analysis",
    element: withAppShell(<IncidentAnalysisPage />),
  },
  {
    path: "/action-center",
    element: withAppShell(<ActionCenterPage />),
  },
  {
    path: "/advisory",
    element: withAppShell(<AdvisoryPage />),
  },
  {
    path: "/stability",
    element: withAppShell(<SystemStabilityPage />),
  },
  {
    path: "/audit-replay",
    element: withAppShell(<AuditReplayPage />),
  },
  {
    path: "/training",
    element: withAppShell(<OperatorTrainingPage />),
  },
  {
    path: "/workflow",
    element: withAppShell(<OperatorWorkflowPage />),
  },
  {
    path: "/certification",
    element: withAppShell(<OperatorCertificationPage />),
  },
  {
    path: "/go-live",
    element: withAppShell(<GoLiveGatePage />),
  },
  {
    path: "/post-go-live",
    element: withAppShell(<PostGoLivePlanPage />),
  },
  {
    path: "/roadmap",
    element: withAppShell(<EvolutionRoadmapPage />),
  },
  {
    path: "/tenants",
    element: withAppShell(<TenantConsolePage />),
  },
  {
    path: "/analytics",
    element: withAppShell(<AnalyticsPage />),
  },
  {
    path: "/forecasting",
    element: withAppShell(<ForecastingPage />),
  },
  {
    path: "/predictive-runs/:runId",
    element: withAppShell(<PredictiveRunDetailPage />),
  },
  {
    path: "/reports/preview",
    element: withAppShell(<ReportPreviewPage />),
  },
  {
    path: "/reports/history",
    element: withAppShell(<ReportsHistoryPage />),
  },
  {
    path: "/topology",
    element: withAppShell(<TopologyPage />),
  },
  {
    path: "/reporting",
    element: withAppShell(<ReportsPage />),
  },
  {
    path: "/simulation",
    element: withAppShell(<SimulationPage />),
  },
  {
    path: "/events",
    element: withAppShell(<EventsPage />),
  },
  {
    path: "/correlations",
    element: withAppShell(<CorrelationsPage />),
  },
  {
    path: "/experiments/compare",
    element: withAppShell(<ExperimentComparePage />),
  },
  {
    path: "/forecast/backtest",
    element: withAppShell(<ForecastBacktestPage />),
  },
  {
    path: "/statistics",
    element: withAppShell(<StatisticsPage />),
  },
  {
    path: "/rollout-monitor",
    element: withAppShell(<RolloutMonitorPage />),
  },
  {
    path: "/analysis-builder",
    element: withAppShell(<AnalysisBuilderPage />),
  },
  {
    path: "/rl-training",
    element: withAppShell(<RLTrainingPage />),
  },
  {
    path: "/servers",
    element: withAppShell(<ServersPage />),
  },
  {
    path: "/servers/:serverId",
    element: withAppShell(<ServerDetailPage />),
  },
  {
    path: "/applications",
    element: withAppShell(<ApplicationsPage />),
  },
  {
    path: "/incidents",
    element: withAppShell(<IncidentsPage />),
  },
  {
    path: "/applications/:applicationId",
    element: withAppShell(<ApplicationDetailPage />),
  },
  {
    path: "/incidents/:incidentId",
    element: withAppShell(<IncidentDetailPage />),
  },
], {
  future: {
    v7_relativeSplatPath: true,
  },
});
