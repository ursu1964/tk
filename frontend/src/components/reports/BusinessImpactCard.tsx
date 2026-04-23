import type { ExecutiveRiskSummary, OperationalBrief, ReportForecastSummary, ReportAnalyticsSummary } from "../../types/report";

type Props = {
  operationalBrief: OperationalBrief;
  forecastSummary: ReportForecastSummary;
  analyticsSummary: ReportAnalyticsSummary;
  executiveSummary: ExecutiveRiskSummary;
};

function getWorkloadNarrative(recommendedStaff: number, p1Count: number, p2Count: number) {
  if (recommendedStaff >= 4 || p1Count >= 5) {
    return "The operating team is likely carrying heavy pressure, so the business cost is showing up as more people, more interruptions, and slower recovery.";
  }
  if (recommendedStaff >= 3 || p2Count >= 10) {
    return "The business effect is noticeable but still manageable if the team focuses on the highest-value incidents first.";
  }
  return "The workload effect looks contained, so the main economic upside is in keeping the situation from growing.";
}

function getValueNarrative(operationalBrief: OperationalBrief, forecastSummary: ReportForecastSummary, executiveSummary: ExecutiveRiskSummary) {
  if (forecastSummary.predicted_breaches >= 3 || executiveSummary.overall_risk === "critical") {
    return "Fixing the highest-impact issue first is likely to protect customer experience, reduce avoidable breach risk, and limit downstream support load.";
  }
  if (forecastSummary.predicted_breaches >= 1 || executiveSummary.overall_risk === "high") {
    return "The best business value is to stabilize the top hotspot early, because that reduces repeat incidents and keeps the response team focused.";
  }
  if (operationalBrief.top_impacted_assets.length > 0) {
    return "The business upside is mainly in protecting the top impacted assets before pressure spreads further into the stack.";
  }
  return "The business value is mostly preventive right now: keep the environment stable so the next wave of work never materializes.";
}

export default function BusinessImpactCard({ operationalBrief, forecastSummary, analyticsSummary, executiveSummary }: Props) {
  const workloadNarrative = getWorkloadNarrative(
    forecastSummary.recommended_staff,
    analyticsSummary.p1_count,
    analyticsSummary.p2_count,
  );
  const valueNarrative = getValueNarrative(operationalBrief, forecastSummary, executiveSummary);
  const customerRisk =
    executiveSummary.overall_risk === "critical" || forecastSummary.predicted_breaches >= 3
      ? "High customer-exposure risk"
      : forecastSummary.predicted_breaches >= 1
        ? "Moderate customer-exposure risk"
        : "Lower customer-exposure risk";

  return (
    <section className="report-section surface-card p-5">
      <div className="mb-4">
        <h2 className="section-header__title">Business Impact</h2>
        <p className="section-header__subtitle">
          This is the place to read the economics-like effect of the current incident picture: customer risk, team workload, and the
          likely value of acting on the top recommendation.
        </p>
      </div>

      <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
        <div className="surface-card p-4">
          <div className="metric-label">Customer exposure</div>
          <div className="mt-1 text-lg font-semibold">{customerRisk}</div>
          <div className="page-state__description mt-2">
            {forecastSummary.predicted_breaches} predicted breach
            {forecastSummary.predicted_breaches === 1 ? "" : "es"} in the current window and an overall risk of{" "}
            {executiveSummary.overall_risk}.
          </div>
        </div>
        <div className="surface-card p-4">
          <div className="metric-label">Team workload</div>
          <div className="mt-1 text-lg font-semibold">{forecastSummary.recommended_staff} staff recommended</div>
          <div className="page-state__description mt-2">
            {workloadNarrative} That is the closest current signal to an operational cost.
          </div>
        </div>
        <div className="surface-card p-4">
          <div className="metric-label">Value of acting now</div>
          <div className="mt-1 text-lg font-semibold">{executiveSummary.headline}</div>
          <div className="page-state__description mt-2">
            {valueNarrative} Top impacted assets:{" "}
            {operationalBrief.top_impacted_assets.length > 0
              ? operationalBrief.top_impacted_assets.join(" · ")
              : "none identified yet."}
          </div>
        </div>
      </div>

      <div className="mt-4 grid grid-cols-1 gap-4 xl:grid-cols-2">
        <div className="surface-card p-4">
          <div className="metric-label">Operational cost pressure</div>
          <div className="mt-2 text-sm text-[var(--text-muted)]">
            More waves, more P1/P2 incidents, and a higher staffing recommendation usually mean more manual work and more time spent
            coordinating instead of fixing.
          </div>
          <div className="mt-3 flex flex-wrap gap-2">
            <span className="project-chip">Waves: {analyticsSummary.wave_count}</span>
            <span className="project-chip">P1: {analyticsSummary.p1_count}</span>
            <span className="project-chip">P2: {analyticsSummary.p2_count}</span>
          </div>
        </div>
        <div className="surface-card p-4">
          <div className="metric-label">What improves if we act</div>
          <div className="mt-2 text-sm text-[var(--text-muted)]">
            The economic upside is usually lower support load, less incident repetition, and faster recovery on the most important
            systems. That is why the top impacted assets matter.
          </div>
          <div className="mt-3 text-sm font-medium text-[var(--text)]">
            {operationalBrief.near_term_expectation}
          </div>
        </div>
      </div>
    </section>
  );
}
