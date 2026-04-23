import type { ReportLearningSummary } from "../../types/report";

type Props = {
  data: ReportLearningSummary;
};

function formatPercent(value: number): string {
  return `${Math.round(value * 1000) / 10}%`;
}

export default function LearningFeedbackCard({ data }: Props) {
  const { action_feedback, forecast_feedback, learning_note } = data;

  return (
    <section className="report-section surface-card p-5">
      <div className="mb-4">
        <h2 className="section-header__title">Learning Feedback</h2>
        <p className="section-header__subtitle">
          This is the part of the system that checks whether past actions and predictive runs are teaching the platform anything useful.
        </p>
      </div>

      <div className="grid grid-cols-1 gap-4 xl:grid-cols-2">
        <div className="surface-card p-4">
          <div className="metric-label">Action outcomes</div>
          <div className="mt-1 text-lg font-semibold">{action_feedback.action_count} recorded actions</div>
          <div className="page-state__description mt-2">
            Success rate: {formatPercent(action_feedback.success_rate)} · recent success rate:{" "}
            {formatPercent(action_feedback.recent_success_rate)}
          </div>
          <div className="mt-3 text-sm text-[var(--text-muted)]">
            The system learns from whether actions actually worked. A rising recent success rate usually means the current response
            playbook is getting better.
          </div>
          <div className="mt-3 flex flex-wrap gap-2">
            <span className="project-chip">Source: {action_feedback.source}</span>
            {action_feedback.top_action ? <span className="project-chip">Top action: {action_feedback.top_action}</span> : null}
            {action_feedback.top_action ? (
              <span className="project-chip">Top action success: {formatPercent(action_feedback.top_action_success_rate)}</span>
            ) : null}
          </div>
          {action_feedback.top_action ? (
            <div className="mt-3 text-sm text-[var(--text-muted)]">
              The most common action has been used {action_feedback.top_action_count} times, so its success rate carries the most weight
              in the current learning signal.
            </div>
          ) : null}
        </div>

        <div className="surface-card p-4">
          <div className="metric-label">Forecast consistency</div>
          <div className="mt-1 text-lg font-semibold">{formatPercent(forecast_feedback.consistency_score)} consistency score</div>
          <div className="page-state__description mt-2">
            {forecast_feedback.run_count} completed runs · trend agreement {formatPercent(forecast_feedback.trend_agreement_rate)}
          </div>
          <div className="mt-3 text-sm text-[var(--text-muted)]">
            This compares stored predictive runs against their baseline and simulation pattern. It is a consistency signal, not a literal
            post-incident truth score.
          </div>
          <div className="mt-3 grid grid-cols-1 gap-2 text-sm md:grid-cols-3">
            <div className="rounded-xl border p-3">
              <div className="metric-label">Peak drift</div>
              <div className="font-semibold">{forecast_feedback.avg_peak_drift}</div>
            </div>
            <div className="rounded-xl border p-3">
              <div className="metric-label">Mean drift</div>
              <div className="font-semibold">{forecast_feedback.avg_mean_drift}</div>
            </div>
            <div className="rounded-xl border p-3">
              <div className="metric-label">Confidence drift</div>
              <div className="font-semibold">{forecast_feedback.avg_confidence_drift}</div>
            </div>
          </div>
          <div className="mt-3 text-sm text-[var(--text-muted)]">
            Lower drift means the forecast behavior is more stable. Higher drift means the model should be treated with more caution.
          </div>
        </div>
      </div>

      <div className="mt-4 rounded-xl border bg-gray-50 p-4 text-sm text-gray-700">{learning_note}</div>
    </section>
  );
}
