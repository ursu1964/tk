import { useEffect, useMemo, useState } from "react";
import { getMetricSeries } from "../../api/analytics";
import type { MetricSeriesPoint } from "../../types/analytics";
import Panel from "../../components/shared/Panel";
import MetricCard from "../../components/shared/MetricCard";
import StatusPill from "../../components/shared/StatusPill";
import EmptyState from "../../components/shared/EmptyState";
import { approxPValue, confidenceInterval95, mean, median, outlierCount, stddev, variance } from "../../lib/statistics";

type SeriesStats = {
  metric_name: string;
  sample_size: number;
  mean: number;
  median: number;
  variance: number;
  stddev: number;
  min: number;
  max: number;
  ci95: { lower: number; upper: number };
  outliers: number;
  p_value?: number | null;
  conclusion: string;
};

function buildStats(metricName: string, points: MetricSeriesPoint[], compare?: MetricSeriesPoint[]): SeriesStats {
  const values = points.map((point) => Number(point.value)).filter((value) => Number.isFinite(value));
  const compareValues = compare?.map((point) => Number(point.value)).filter((value) => Number.isFinite(value)) ?? [];
  const summary = {
    metric_name: metricName,
    sample_size: values.length,
    mean: mean(values),
    median: median(values),
    variance: variance(values),
    stddev: stddev(values),
    min: values.length ? Math.min(...values) : 0,
    max: values.length ? Math.max(...values) : 0,
    ci95: confidenceInterval95(values),
    outliers: outlierCount(values),
    p_value: compareValues.length ? approxPValue(values, compareValues) : null,
    conclusion: "stable",
  } as SeriesStats;

  if (summary.p_value != null && summary.p_value < 0.05) {
    summary.conclusion = "statistically different";
  } else if (summary.outliers > 0) {
    summary.conclusion = "requires review";
  }

  return summary;
}

function MiniBars({ points, color }: { points: MetricSeriesPoint[]; color: string }) {
  const values = points.map((point) => point.value);
  if (!values.length) return <EmptyState title="No values" />;
  const max = Math.max(...values);
  return (
    <div className="flex h-44 items-end gap-1 rounded-xl bg-slate-50 p-3">
      {values.map((value, index) => (
        <div
          key={`${index}-${value}`}
          className="flex-1 rounded-t"
          style={{
            height: `${Math.max((value / (max || 1)) * 100, 4)}%`,
            backgroundColor: color,
            opacity: 0.35 + (index / Math.max(values.length, 1)) * 0.55,
          }}
          title={value.toFixed(2)}
        />
      ))}
    </div>
  );
}

export default function StatisticalAnalysisPanel() {
  const [primaryMetric, setPrimaryMetric] = useState("request_rate");
  const [compareMetric, setCompareMetric] = useState("latency_p95");
  const [primarySeries, setPrimarySeries] = useState<MetricSeriesPoint[]>([]);
  const [compareSeries, setCompareSeries] = useState<MetricSeriesPoint[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function load() {
      try {
        setLoading(true);
        const [primary, compare] = await Promise.all([
          getMetricSeries(primaryMetric, 30),
          getMetricSeries(compareMetric, 30),
        ]);
        setPrimarySeries(primary.series);
        setCompareSeries(compare.series);
        setError(null);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Failed to load metric series");
      } finally {
        setLoading(false);
      }
    }

    void load();
  }, [primaryMetric, compareMetric]);

  const primaryStats = useMemo(() => buildStats(primaryMetric, primarySeries, compareSeries), [primaryMetric, primarySeries, compareSeries]);
  const compareStats = useMemo(() => buildStats(compareMetric, compareSeries, primarySeries), [compareMetric, compareSeries, primarySeries]);

  if (loading) {
    return <div className="p-6">Loading statistical analysis...</div>;
  }

  if (error) {
    return <div className="p-6 text-red-600">Failed to load statistical analysis: {error}</div>;
  }

  return (
    <div className="space-y-6">
      <Panel title="Statistical Analysis Panel" subtitle="Confidence intervals, outlier detection, and approximate significance on live metrics.">
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
          <label className="space-y-2 text-sm font-medium text-gray-700">
            <div>Primary metric</div>
            <input
              className="w-full rounded-xl border px-3 py-2"
              value={primaryMetric}
              onChange={(event) => setPrimaryMetric(event.target.value)}
            />
          </label>
          <label className="space-y-2 text-sm font-medium text-gray-700">
            <div>Comparison metric</div>
            <input
              className="w-full rounded-xl border px-3 py-2"
              value={compareMetric}
              onChange={(event) => setCompareMetric(event.target.value)}
            />
          </label>
        </div>
      </Panel>

      <div className="grid grid-cols-1 gap-6 xl:grid-cols-2">
        <Panel title={primaryStats.metric_name} subtitle="Primary metric statistics." action={<StatusPill label={primaryStats.conclusion} tone={primaryStats.conclusion === "stable" ? "stable" : "warning"} />}>
          <div className="grid grid-cols-2 gap-3 md:grid-cols-3">
            <MetricCard label="Samples" value={primaryStats.sample_size} />
            <MetricCard label="Mean" value={primaryStats.mean.toFixed(3)} />
            <MetricCard label="Median" value={primaryStats.median.toFixed(3)} />
            <MetricCard label="Variance" value={primaryStats.variance.toFixed(3)} />
            <MetricCard label="Std dev" value={primaryStats.stddev.toFixed(3)} />
            <MetricCard label="Outliers" value={primaryStats.outliers} />
          </div>
          <div className="mt-4">
            <MiniBars points={primarySeries} color="#2563eb" />
          </div>
          <div className="mt-4 rounded-xl border p-3 text-sm text-gray-700">
            95% CI: {primaryStats.ci95.lower.toFixed(3)} → {primaryStats.ci95.upper.toFixed(3)}
          </div>
        </Panel>

        <Panel title={compareStats.metric_name} subtitle="Comparison metric statistics." action={<StatusPill label={compareStats.conclusion} tone={compareStats.conclusion === "stable" ? "stable" : "warning"} />}>
          <div className="grid grid-cols-2 gap-3 md:grid-cols-3">
            <MetricCard label="Samples" value={compareStats.sample_size} />
            <MetricCard label="Mean" value={compareStats.mean.toFixed(3)} />
            <MetricCard label="Median" value={compareStats.median.toFixed(3)} />
            <MetricCard label="Variance" value={compareStats.variance.toFixed(3)} />
            <MetricCard label="Std dev" value={compareStats.stddev.toFixed(3)} />
            <MetricCard label="Outliers" value={compareStats.outliers} />
          </div>
          <div className="mt-4">
            <MiniBars points={compareSeries} color="#7c3aed" />
          </div>
          <div className="mt-4 rounded-xl border p-3 text-sm text-gray-700">
            95% CI: {compareStats.ci95.lower.toFixed(3)} → {compareStats.ci95.upper.toFixed(3)}
          </div>
        </Panel>
      </div>

      <Panel title="Interpretation" subtitle="A lightweight significance estimate based on the two samples.">
        <div className="grid grid-cols-1 gap-3 md:grid-cols-3">
          <MetricCard label="Approx. p-value" value={compareStats.p_value == null ? "n/a" : compareStats.p_value.toFixed(4)} />
          <MetricCard label="Primary conclusion" value={primaryStats.conclusion} />
          <MetricCard label="Comparison conclusion" value={compareStats.conclusion} />
        </div>
        <div className="mt-4 rounded-xl border p-4 text-sm text-gray-700">
          Use this panel for threshold review, confidence band checks, and outlier inspection before promoting a new metric policy or model.
        </div>
      </Panel>
    </div>
  );
}
