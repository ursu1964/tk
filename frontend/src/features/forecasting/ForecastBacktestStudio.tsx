import { useEffect, useMemo, useState } from "react";
import { getIncidentsOverTime } from "../../api/analytics";
import { getPredictiveRuns, getPredictiveRun } from "../../api/predictive";
import { listIncidents } from "../../api/incidents";
import type { IncidentRead } from "../../types/incident";
import type { IncidentTrendItem } from "../../types/analytics";
import type { PredictiveRun } from "../../types/predictive";
import Panel from "../../components/shared/Panel";
import MetricCard from "../../components/shared/MetricCard";
import StatusPill from "../../components/shared/StatusPill";
import EmptyState from "../../components/shared/EmptyState";
import ChartShell from "../../components/shared/ChartShell";

function MiniSeries({ points, color }: { points: Array<{ x: number; y: number }>; color: string }) {
  if (!points.length) return <EmptyState title="No series data" />;
  const width = 620;
  const height = 180;
  const xs = points.map((point) => point.x);
  const ys = points.map((point) => point.y);
  const minX = Math.min(...xs);
  const maxX = Math.max(...xs);
  const minY = Math.min(...ys);
  const maxY = Math.max(...ys);
  const scaleX = (x: number) => ((x - minX) / (maxX - minX || 1)) * (width - 20) + 10;
  const scaleY = (y: number) => height - (((y - minY) / (maxY - minY || 1)) * (height - 20) + 10);
  const path = points.map((point, index) => `${index === 0 ? "M" : "L"} ${scaleX(point.x)} ${scaleY(point.y)}`).join(" ");
  return (
    <svg viewBox={`0 0 ${width} ${height}`} className="h-[180px] w-full rounded-xl bg-slate-50">
      <path d={path} fill="none" stroke={color} strokeWidth={2.5} />
      {points.map((point) => (
        <circle key={`${point.x}-${point.y}`} cx={scaleX(point.x)} cy={scaleY(point.y)} r={3.5} fill={color} />
      ))}
    </svg>
  );
}

function residualTone(value: number) {
  if (Math.abs(value) > 5) return "critical" as const;
  if (Math.abs(value) > 2) return "warning" as const;
  return "stable" as const;
}

export default function ForecastBacktestStudio() {
  const [incidents, setIncidents] = useState<IncidentRead[]>([]);
  const [series, setSeries] = useState<IncidentTrendItem[]>([]);
  const [selectedIncidentId, setSelectedIncidentId] = useState<string>("");
  const [selectedRunId, setSelectedRunId] = useState<string>("");
  const [runs, setRuns] = useState<PredictiveRun[]>([]);
  const [selectedRun, setSelectedRun] = useState<PredictiveRun | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function load() {
      try {
        setLoading(true);
        const [incidentRows, trendRows] = await Promise.all([listIncidents(20, 0), getIncidentsOverTime()]);
        setIncidents(incidentRows);
        setSeries(trendRows);
        setSelectedIncidentId(incidentRows[0]?.sys_id ?? "");
        setError(null);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Failed to load backtest data");
      } finally {
        setLoading(false);
      }
    }

    void load();
  }, []);

  useEffect(() => {
    async function loadRuns() {
      if (!selectedIncidentId) {
        setRuns([]);
        setSelectedRun(null);
        return;
      }
      try {
        const history = await getPredictiveRuns(selectedIncidentId, 8);
        setRuns(history);
        const latest = history[0] ?? null;
        setSelectedRun(latest);
        setSelectedRunId(latest?.id ?? "");
      } catch (err) {
        setError(err instanceof Error ? err.message : "Failed to load predictive history");
      }
    }

    void loadRuns();
  }, [selectedIncidentId]);

  useEffect(() => {
    async function loadSelected() {
      if (!selectedRunId) return;
      const run = runs.find((item) => item.id === selectedRunId);
      if (run) {
        setSelectedRun(run);
        return;
      }
      try {
        setSelectedRun(await getPredictiveRun(selectedRunId));
      } catch (err) {
        setError(err instanceof Error ? err.message : "Failed to load selected predictive run");
      }
    }

    void loadSelected();
  }, [runs, selectedRunId]);

  const residuals = useMemo(() => {
    const forecastPoints = selectedRun?.forecast.points ?? [];
    return forecastPoints.map((point, index) => {
      const actual = Number(series[index]?.incident_count ?? 0);
      const residual = actual - point.value;
      return {
        step: point.step,
        forecast: point.value,
        actual,
        residual,
      };
    });
  }, [selectedRun, series]);

  if (loading) {
    return <div className="p-6">Loading forecast backtest studio...</div>;
  }

  if (error) {
    return <div className="p-6 text-red-600">Failed to load forecast backtest studio: {error}</div>;
  }

  return (
    <div className="space-y-6">
      <Panel title="Forecast Backtest Studio" subtitle="Historical forecast validation with residuals, error curves, and run comparison.">
        <div className="grid grid-cols-1 gap-3 md:grid-cols-3">
          <MetricCard label="Incidents" value={incidents.length} />
          <MetricCard label="Trend points" value={series.length} />
          <MetricCard label="Forecast runs" value={runs.length} />
        </div>
      </Panel>

      <Panel title="Select incident" subtitle="Backtests are organized around the incident anchor.">
        <select
          className="w-full max-w-xl rounded-xl border px-3 py-2"
          value={selectedIncidentId}
          onChange={(event) => setSelectedIncidentId(event.target.value)}
        >
          {incidents.map((incident) => (
            <option key={incident.sys_id} value={incident.sys_id}>
              {incident.number} · {incident.short_description ?? incident.correlation_display ?? "incident"}
            </option>
          ))}
        </select>
      </Panel>

      <div className="grid grid-cols-1 gap-6 xl:grid-cols-[380px_minmax(0,1fr)]">
        <Panel title="Run history" subtitle="Latest predictive runs for the selected incident.">
          <div className="space-y-2">
            {runs.length === 0 ? (
              <EmptyState title="No predictive history" />
            ) : (
              runs.map((run) => (
                <button
                  key={run.id}
                  type="button"
                  onClick={() => setSelectedRunId(run.id)}
                  className={`w-full rounded-xl border p-3 text-left transition ${
                    selectedRunId === run.id ? "border-slate-900 bg-slate-50" : "hover:bg-slate-50"
                  }`}
                >
                  <div className="flex items-center justify-between gap-3">
                    <div className="font-medium">{run.scenario_code}</div>
                    <StatusPill label={run.status} tone={run.status === "completed" ? "stable" : run.status === "failed" ? "critical" : "warning"} />
                  </div>
                  <div className="mt-1 text-xs text-gray-500">
                    peak {run.forecast.peak.toFixed(2)} · mean {run.forecast.mean.toFixed(2)} · confidence {run.forecast.confidence.toFixed(2)}
                  </div>
                </button>
              ))
            )}
          </div>
        </Panel>

        <div className="space-y-6">
          {selectedRun ? (
            <>
              <Panel title="Forecast comparison" subtitle={`${selectedRun.scenario_code} · ${selectedRun.scenario_description ?? "no description"}`}>
                <div className="grid grid-cols-1 gap-3 md:grid-cols-4">
                  <MetricCard label="Trend" value={selectedRun.forecast.trend} />
                  <MetricCard label="Peak" value={selectedRun.forecast.peak.toFixed(2)} />
                  <MetricCard label="Mean" value={selectedRun.forecast.mean.toFixed(2)} />
                  <MetricCard label="Confidence" value={selectedRun.forecast.confidence.toFixed(2)} />
                </div>
                <div className="mt-4 grid grid-cols-1 gap-6 xl:grid-cols-2">
                  <ChartShell title="Forecast vs actual" subtitle="Backtest overlay against the incident trend.">
                    <MiniSeries
                      color="#2563eb"
                      points={selectedRun.forecast.points.map((point) => ({ x: point.step, y: point.value }))}
                    />
                  </ChartShell>
                  <ChartShell title="Residual curve" subtitle="Positive values mean the forecast underpredicted observed volume.">
                    <MiniSeries color="#7c3aed" points={residuals.map((point) => ({ x: point.step, y: point.residual }))} />
                  </ChartShell>
                </div>
              </Panel>

              <Panel title="Residuals" subtitle="Step-by-step forecast error analysis.">
                <div className="space-y-2">
                  {residuals.map((row) => (
                    <div key={row.step} className="rounded-xl border p-3 text-sm">
                      <div className="flex items-center justify-between gap-3">
                        <div className="font-medium">Step {row.step}</div>
                        <StatusPill
                          label={`${row.residual >= 0 ? "+" : ""}${row.residual.toFixed(2)}`}
                          tone={residualTone(row.residual)}
                        />
                      </div>
                      <div className="mt-1 text-gray-600">
                        forecast {row.forecast.toFixed(2)} · actual {row.actual.toFixed(2)}
                      </div>
                    </div>
                  ))}
                </div>
              </Panel>

              <Panel title="Error curve" subtitle="Comparison metrics from the predictive run.">
                <div className="grid grid-cols-1 gap-3 md:grid-cols-3">
                  <MetricCard label="Peak delta" value={(selectedRun.comparison.peak_delta ?? 0).toFixed(2)} />
                  <MetricCard label="Mean delta" value={(selectedRun.comparison.mean_delta ?? 0).toFixed(2)} />
                  <MetricCard label="Confidence delta" value={(selectedRun.comparison.confidence_delta ?? 0).toFixed(2)} />
                </div>
                <div className="mt-4 overflow-auto rounded-xl border">
                  <table className="min-w-full text-sm">
                    <thead className="bg-slate-50 text-left">
                      <tr>
                        <th className="px-4 py-3">Step</th>
                        <th className="px-4 py-3">Forecast</th>
                        <th className="px-4 py-3">Actual</th>
                        <th className="px-4 py-3">Residual</th>
                      </tr>
                    </thead>
                    <tbody>
                      {residuals.map((row) => (
                        <tr key={row.step} className="border-t">
                          <td className="px-4 py-3">{row.step}</td>
                          <td className="px-4 py-3">{row.forecast.toFixed(2)}</td>
                          <td className="px-4 py-3">{row.actual.toFixed(2)}</td>
                          <td className="px-4 py-3">{row.residual.toFixed(2)}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </Panel>
            </>
          ) : (
            <EmptyState title="No predictive run selected" />
          )}
        </div>
      </div>
    </div>
  );
}
