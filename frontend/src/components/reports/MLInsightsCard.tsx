import type { AutonomyMlDashboard } from "../../types/report";

type Props = {
  data: AutonomyMlDashboard | null;
  onRecompute: () => void;
};

export default function MLInsightsCard({ data, onRecompute }: Props) {
  if (!data) {
    return (
      <section className="rounded-2xl border bg-white p-5 shadow-sm">
        <h2 className="mb-4 text-lg font-semibold">ML Insights</h2>
        <div className="text-sm text-gray-500">No ML insights loaded.</div>
        <div className="mt-4">
          <button className="rounded-xl border px-4 py-2 text-sm font-medium" onClick={onRecompute}>
            Recompute ML Insights
          </button>
        </div>
      </section>
    );
  }

  const trendMeaning =
    data.forecast.trend === "up"
      ? "the forecast is pointing toward more pressure"
      : data.forecast.trend === "down"
        ? "the forecast is calming down"
        : "the forecast looks steady";
  const anomalyMeaning =
    data.anomaly.level === "high"
      ? "the model sees a strong unusual pattern"
      : data.anomaly.level === "medium"
        ? "the model sees a moderate unusual pattern"
        : "the model does not see a strong anomaly right now";

  return (
    <section className="rounded-2xl border bg-white p-5 shadow-sm">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h2 className="text-lg font-semibold">ML Insights</h2>
        <button className="rounded-xl border px-4 py-2 text-sm font-medium" onClick={onRecompute}>
          Recompute
        </button>
      </div>

      <div className="mt-4 rounded-xl border bg-[var(--surface-soft)] p-3 text-sm text-[var(--text-muted)]">
        <div className="font-semibold text-[var(--text)]">What this means</div>
        <div className="mt-1">The model says {trendMeaning}, and {anomalyMeaning}.</div>
        <div className="mt-1">
          In practice, that helps you judge whether the current pattern is likely to keep growing, flatten out, or need a different action
          than the default recommendation.
        </div>
      </div>

      <div className="mt-4 grid grid-cols-2 gap-3 md:grid-cols-3">
        <div className="rounded-xl border p-3">
          <div className="text-sm text-gray-500">Trend</div>
          <div className="mt-1 text-lg font-semibold">{data.forecast.trend}</div>
        </div>
        <div className="rounded-xl border p-3">
          <div className="text-sm text-gray-500">Confidence</div>
          <div className="mt-1 text-lg font-semibold">{data.forecast.confidence}</div>
        </div>
        <div className="rounded-xl border p-3">
          <div className="text-sm text-gray-500">Anomaly</div>
          <div className="mt-1 text-lg font-semibold">
            {data.anomaly.level} · {data.anomaly.score}
          </div>
        </div>
      </div>

      <div className="mt-4 space-y-3">
        {data.summary.map((item) => (
          <div key={item} className="rounded-xl border p-3 text-sm text-gray-700">
            {item}
          </div>
        ))}
      </div>

      <div className="mt-4 space-y-3">
        {data.tuning.map((item) => (
          <div key={item.action} className="rounded-xl border p-3">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div className="font-medium">{item.action}</div>
              <div className="text-sm text-gray-500">
                tuned {item.tuned_score} · factor {item.tuning_factor}
              </div>
            </div>
            <div className="mt-1 text-sm text-gray-700">
              Success rate {item.success_rate} across {item.evidence_count} evidence event(s)
            </div>
          </div>
        ))}
      </div>

      <div className="mt-4 space-y-2">
        {data.policy.recommendations.map((item) => (
          <div key={item} className="rounded-xl border p-3 text-sm text-gray-700">
            {item}
          </div>
        ))}
      </div>
    </section>
  );
}
