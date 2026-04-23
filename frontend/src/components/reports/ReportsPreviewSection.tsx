import ExecutiveRiskSummaryCard from "./ExecutiveRiskSummaryCard";
import BusinessImpactCard from "./BusinessImpactCard";
import LearningFeedbackCard from "./LearningFeedbackCard";
import OperationalBriefCard from "./OperationalBriefCard";
import RecommendedActionsSection from "./RecommendedActionsSection";
import ReportAnalyticsSection from "./ReportAnalyticsSection";
import ReportForecastSection from "./ReportForecastSection";
import ReportPreviewHeader from "./ReportPreviewHeader";
import type { ReportPack } from "../../types/report";

type Props = {
  data: ReportPack;
  preset: string;
  printMode: boolean;
  currentTenantId: string | null;
  currentTenantDisplayName: string | null;
  currentTenantEnvironment: string;
  activeIncidentCount: number;
  allowedActionsCount: number;
  systemsCount: number;
  auditTrailCount: number;
  traceabilityCount: number;
  approvalCount: number;
  role: string;
  controlPlaneReleaseAllowed: boolean;
  controlPlaneOverrideAllowed: boolean;
  controlPlanePolicyDecisions: number;
  controlPlaneState: string;
  onPresetChange: (preset: string) => void;
  onTogglePrintMode: () => void;
  onPrint: () => void;
  onSaveSnapshot: () => void;
};

export default function ReportsPreviewSection({
  data,
  preset,
  printMode,
  currentTenantId,
  currentTenantDisplayName,
  currentTenantEnvironment,
  activeIncidentCount,
  allowedActionsCount,
  systemsCount,
  auditTrailCount,
  traceabilityCount,
  approvalCount,
  role,
  controlPlaneReleaseAllowed,
  controlPlaneOverrideAllowed,
  controlPlanePolicyDecisions,
  controlPlaneState,
  onPresetChange,
  onTogglePrintMode,
  onPrint,
  onSaveSnapshot,
}: Props) {
  return (
    <>
      <ReportPreviewHeader
        title={data.title}
        window={data.window}
        preset={preset}
        printMode={printMode}
        onPresetChange={onPresetChange}
        onTogglePrintMode={onTogglePrintMode}
        onPrint={onPrint}
        onSaveSnapshot={onSaveSnapshot}
      />

      <ExecutiveRiskSummaryCard data={data.executive_summary} />
      <BusinessImpactCard
        operationalBrief={data.operational_brief}
        forecastSummary={data.forecast_summary}
        analyticsSummary={data.analytics_summary}
        executiveSummary={data.executive_summary}
      />
      <LearningFeedbackCard data={data.learning_summary} />
      <section className="report-section surface-card p-5">
        <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 className="section-header__title">Enterprise Oversight</h2>
            <p className="section-header__subtitle">Tenant scope, backend role gates, and audit evidence at a glance.</p>
          </div>
          <div className="page-state__description">
            {currentTenantDisplayName ? `${currentTenantDisplayName} · ${currentTenantEnvironment}` : "Tenant context unavailable"}
          </div>
        </div>

        <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
          <div className="surface-card p-4">
            <div className="metric-label">Which tenant this report is about</div>
            <div className="mt-1 text-lg font-semibold">{currentTenantId ?? "n/a"}</div>
            <div className="page-state__description">
              {currentTenantDisplayName ?? "n/a"} · this is the scope you are currently reviewing.
            </div>
          </div>
          <div className="surface-card p-4">
            <div className="metric-label">Who is allowed to act</div>
            <div className="mt-1 text-lg font-semibold">{role}</div>
            <div className="page-state__description">
              The backend policy decides whether this role can release, override, or only review.
            </div>
          </div>
          <div className="surface-card p-4">
            <div className="metric-label">How much proof is attached</div>
            <div className="mt-1 text-lg font-semibold">{auditTrailCount} events</div>
            <div className="page-state__description">
              {traceabilityCount} traceability notes · {approvalCount} approvals. More evidence means the report is easier to trust and
              explain.
            </div>
          </div>
        </div>

        <div className="mt-4 grid grid-cols-1 gap-4 md:grid-cols-2">
          <div className="surface-card p-4">
            <div className="metric-label">What is active right now</div>
            <div className="mt-2 grid grid-cols-2 gap-3 text-sm">
              <div>
                <div className="metric-label">Open incidents</div>
                <div className="font-semibold">{activeIncidentCount}</div>
              </div>
              <div>
                <div className="metric-label">Actions available</div>
                <div className="font-semibold">{allowedActionsCount}</div>
              </div>
              <div>
                <div className="metric-label">Systems</div>
                <div className="font-semibold">{systemsCount}</div>
              </div>
              <div>
                <div className="metric-label">Environment</div>
                <div className="font-semibold">{currentTenantEnvironment}</div>
              </div>
            </div>
            <div className="mt-3 text-sm text-[var(--text-muted)]">
              More active incidents means the system is under more pressure. More allowed actions means the operator has more options to
              respond.
            </div>
          </div>
          <div className="surface-card p-4">
            <div className="metric-label">What the control layer will allow</div>
            <div className="mt-2 grid grid-cols-2 gap-3 text-sm">
              <div>
                <div className="metric-label">Release allowed</div>
                <div className="font-semibold">{controlPlaneReleaseAllowed ? "Yes" : "No"}</div>
              </div>
              <div>
                <div className="metric-label">Override allowed</div>
                <div className="font-semibold">{controlPlaneOverrideAllowed ? "Yes" : "No"}</div>
              </div>
              <div>
                <div className="metric-label">Policy checks</div>
                <div className="font-semibold">{controlPlanePolicyDecisions}</div>
              </div>
              <div>
                <div className="metric-label">Control-plane state</div>
                <div className="font-semibold">{controlPlaneState}</div>
              </div>
            </div>
            <div className="mt-3 text-sm text-[var(--text-muted)]">
              If release or override is blocked, the policy engine is telling you to slow down and inspect the evidence first.
            </div>
          </div>
        </div>
      </section>

      <div className="grid grid-cols-1 gap-6 xl:grid-cols-2">
        <ReportAnalyticsSection data={data.analytics_summary} />
        <ReportForecastSection data={data.forecast_summary} />
      </div>

      <OperationalBriefCard data={data.operational_brief} />
      <RecommendedActionsSection items={data.recommended_actions} />
    </>
  );
}
