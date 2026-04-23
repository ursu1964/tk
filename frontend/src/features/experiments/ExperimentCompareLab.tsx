import { useEffect, useMemo, useState } from "react";
import { backtestMLOpsModel, getMLOpsOverview } from "../../api/experiments";
import type { MLOpsBacktest, MLOpsModel, MLOpsOverview } from "../../types/report";
import type { ExperimentComparison } from "../../types/experiments";
import Panel from "../../components/shared/Panel";
import MetricCard from "../../components/shared/MetricCard";
import StatusPill from "../../components/shared/StatusPill";
import EmptyState from "../../components/shared/EmptyState";
import ChartShell from "../../components/shared/ChartShell";
import { compareBacktests } from "../../api/experiments";

function numericMetrics(metrics: Record<string, unknown>) {
  return Object.entries(metrics)
    .map(([name, value]) => [name, Number(value)] as const)
    .filter(([, value]) => Number.isFinite(value));
}

function MiniLineChart({ points, color }: { points: Array<{ x: number; y: number }>; color: string }) {
  if (points.length === 0) return <div className="text-sm text-gray-500">No data</div>;
  const width = 520;
  const height = 180;
  const minX = Math.min(...points.map((point) => point.x));
  const maxX = Math.max(...points.map((point) => point.x));
  const minY = Math.min(...points.map((point) => point.y));
  const maxY = Math.max(...points.map((point) => point.y));
  const normalizeX = (x: number) => ((x - minX) / (maxX - minX || 1)) * (width - 20) + 10;
  const normalizeY = (y: number) => height - (((y - minY) / (maxY - minY || 1)) * (height - 20) + 10);
  const path = points
    .map((point, index) => `${index === 0 ? "M" : "L"} ${normalizeX(point.x)} ${normalizeY(point.y)}`)
    .join(" ");

  return (
    <svg viewBox={`0 0 ${width} ${height}`} className="h-[180px] w-full rounded-xl bg-slate-50">
      <path d={path} fill="none" stroke={color} strokeWidth={2.5} />
      {points.map((point) => (
        <circle key={`${point.x}-${point.y}`} cx={normalizeX(point.x)} cy={normalizeY(point.y)} r={3.5} fill={color} />
      ))}
    </svg>
  );
}

function modelLabel(model: MLOpsModel | null) {
  if (!model) return "n/a";
  return `${model.model_name} v${model.version}`;
}

export default function ExperimentCompareLab() {
  const [overview, setOverview] = useState<MLOpsOverview | null>(null);
  const [baselineModelId, setBaselineModelId] = useState<string>("");
  const [candidateModelId, setCandidateModelId] = useState<string>("");
  const [baselineBacktest, setBaselineBacktest] = useState<MLOpsBacktest | null>(null);
  const [candidateBacktest, setCandidateBacktest] = useState<MLOpsBacktest | null>(null);
  const [comparison, setComparison] = useState<ExperimentComparison | null>(null);
  const [loading, setLoading] = useState(true);
  const [comparisonLoading, setComparisonLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [comparisonError, setComparisonError] = useState<string | null>(null);

  useEffect(() => {
    async function load() {
      try {
        setLoading(true);
        const result = await getMLOpsOverview();
        setOverview(result);
        setBaselineModelId(result.models[0]?.id ?? "");
        setCandidateModelId(result.models[1]?.id ?? result.models[0]?.id ?? "");
        setError(null);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Failed to load experiments");
      } finally {
        setLoading(false);
      }
    }

    void load();
  }, []);

  useEffect(() => {
    async function loadComparison() {
      if (!baselineModelId || !candidateModelId) {
        setComparison(null);
        setBaselineBacktest(null);
        setCandidateBacktest(null);
        return;
      }
      try {
        setComparisonLoading(true);
        setComparisonError(null);
        const [baseline, candidate] = await Promise.all([
          backtestMLOpsModel(baselineModelId),
          backtestMLOpsModel(candidateModelId),
        ]);
        setBaselineBacktest(baseline);
        setCandidateBacktest(candidate);
        setComparison(compareBacktests(baseline, candidate));
        setError(null);
      } catch (err) {
        setComparisonError(err instanceof Error ? err.message : "Failed to load backtests");
      } finally {
        setComparisonLoading(false);
      }
    }

    void loadComparison();
  }, [baselineModelId, candidateModelId]);

  const baselineMetrics = useMemo(() => numericMetrics(baselineBacktest?.metrics ?? {}), [baselineBacktest]);
  const candidateMetrics = useMemo(() => numericMetrics(candidateBacktest?.metrics ?? {}), [candidateBacktest]);

  if (loading) {
    return <div className="p-6">Loading experiment compare lab...</div>;
  }

  if (error) {
    return <div className="p-6 text-red-600">Failed to load experiments: {error}</div>;
  }

  if (!overview) {
    return <EmptyState title="No MLOps data available" description="The backend returned no models or experiments." />;
  }

  if (!overview.models.length) {
    return (
      <EmptyState
        title="No models yet"
        description="Train a model first, then come back here to compare baseline and candidate backtests."
      />
    );
  }

  return (
    <div className="space-y-6">
      <Panel
        title="Experiment Compare Lab"
        subtitle="Side-by-side MLOps model comparison with regression detection and backtest evidence."
        action={<StatusPill label={comparison?.regression_detected ? "Regression detected" : "No regression"} tone={comparison?.regression_detected ? "warning" : "stable"} />}
      >
        <div className="grid grid-cols-1 gap-3 md:grid-cols-4">
          <MetricCard label="Models" value={overview.models.length} />
          <MetricCard label="Experiments" value={overview.experiments.length} />
          <MetricCard label="Approvals" value={overview.approvals.length} />
          <MetricCard label="Rollbacks" value={overview.rollbacks.length} />
        </div>
      </Panel>

      <Panel title="Select models" subtitle="Choose a baseline and a candidate to compare.">
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
          <label className="space-y-2 text-sm font-medium text-gray-700">
            <div>Baseline model</div>
            <select
              className="w-full rounded-xl border px-3 py-2"
              value={baselineModelId}
              onChange={(event) => setBaselineModelId(event.target.value)}
            >
              {overview.models.map((model) => (
                <option key={model.id} value={model.id}>
                  {modelLabel(model)}
                </option>
              ))}
            </select>
          </label>
          <label className="space-y-2 text-sm font-medium text-gray-700">
            <div>Candidate model</div>
            <select
              className="w-full rounded-xl border px-3 py-2"
              value={candidateModelId}
              onChange={(event) => setCandidateModelId(event.target.value)}
            >
              {overview.models.map((model) => (
                <option key={model.id} value={model.id}>
                  {modelLabel(model)}
                </option>
              ))}
            </select>
          </label>
        </div>
      </Panel>

      {comparison ? (
        <div className="grid grid-cols-1 gap-6 xl:grid-cols-2">
          <Panel title="Baseline" subtitle={modelLabel(comparison.baseline)}>
            <div className="grid grid-cols-2 gap-3">
              <MetricCard label="Drift score" value={comparison.baseline?.drift_score.toFixed(3) ?? "n/a"} />
              <MetricCard label="Status" value={comparison.baseline?.status ?? "n/a"} />
            </div>
            <div className="mt-4">
              <MiniLineChart
                color="#2563eb"
                points={(baselineBacktest?.results ?? []).map((point) => ({ x: point.index, y: point.actual }))}
              />
            </div>
          </Panel>

          <Panel title="Candidate" subtitle={modelLabel(comparison.candidate)}>
            <div className="grid grid-cols-2 gap-3">
              <MetricCard label="Drift score" value={comparison.candidate?.drift_score.toFixed(3) ?? "n/a"} />
              <MetricCard label="Status" value={comparison.candidate?.status ?? "n/a"} />
            </div>
            <div className="mt-4">
              <MiniLineChart
                color="#7c3aed"
                points={(candidateBacktest?.results ?? []).map((point) => ({ x: point.index, y: point.actual }))}
              />
            </div>
          </Panel>
        </div>
      ) : null}

      <div className="grid grid-cols-1 gap-6 xl:grid-cols-2">
        <ChartShell title="Metric comparison" subtitle="Numeric deltas across the selected backtests.">
          {comparisonLoading ? (
            <div className="text-sm text-gray-500">Loading backtests...</div>
          ) : comparisonError ? (
            <EmptyState
              title="Backtest not available"
              description="The selected models could not be backtested right now. Try a different pair or train a fresh model."
            />
          ) : (
            <div className="space-y-3">
              {comparison?.metrics.length ? (
                comparison.metrics.map((metric) => (
                  <div key={metric.name} className="rounded-xl border p-3 text-sm">
                    <div className="flex items-center justify-between gap-3">
                      <div className="font-medium">{metric.name}</div>
                      <StatusPill
                        label={metric.delta && metric.delta < 0 ? "Down" : metric.delta && metric.delta > 0 ? "Up" : "Flat"}
                        tone={metric.delta && metric.delta > 0 ? "warning" : metric.delta && metric.delta < 0 ? "critical" : "stable"}
                      />
                    </div>
                    <div className="mt-1 text-gray-600">
                      baseline {metric.baseline?.toFixed(3) ?? "n/a"} · candidate {metric.value.toFixed(3)} · delta{" "}
                      {metric.delta?.toFixed(3) ?? "0.000"}
                    </div>
                  </div>
                ))
              ) : (
                <EmptyState title="No numeric metric comparison available" />
              )}
            </div>
          )}
        </ChartShell>

        <Panel title="Regression analysis" subtitle="Flagged when the candidate worsens on a quality-oriented metric.">
          {comparison?.regression_detected ? (
            <div className="space-y-2">
              {comparison.regressions.map((item) => (
                <div key={item} className="rounded-xl border border-amber-300 bg-amber-50 p-3 text-sm text-amber-900">
                  {item}
                </div>
              ))}
            </div>
          ) : (
            <EmptyState title="No regression detected" description="Candidate backtest is not worse than baseline on the tracked metrics." />
          )}
        </Panel>
      </div>

      <Panel title="Backtest evidence" subtitle="Raw model metrics used to make the comparison.">
        <div className="grid grid-cols-1 gap-6 xl:grid-cols-2">
          <div className="rounded-xl border p-4">
            <div className="text-sm font-medium">Baseline metrics</div>
            <pre className="mt-2 overflow-auto rounded-lg bg-slate-50 p-3 text-xs">{JSON.stringify(baselineMetrics, null, 2)}</pre>
          </div>
          <div className="rounded-xl border p-4">
            <div className="text-sm font-medium">Candidate metrics</div>
            <pre className="mt-2 overflow-auto rounded-lg bg-slate-50 p-3 text-xs">{JSON.stringify(candidateMetrics, null, 2)}</pre>
          </div>
        </div>
      </Panel>
    </div>
  );
}
