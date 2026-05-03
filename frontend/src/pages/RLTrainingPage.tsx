import { useEffect, useMemo, useState } from "react";
import { useSearchParams } from "react-router-dom";
import Header from "../components/layout/Header";
import { getRLDataset, trainRL } from "../api/rl";
import type { RLDatasetSample, RLTrainResult } from "../types/rl";

function formatReward(value: number) {
  if (Number.isNaN(value)) return "n/a";
  return value.toFixed(2);
}

function displayScenarioLabel(code: string) {
  if (!code) return "unassigned";
  return code
    .split("_")
    .filter(Boolean)
    .map((part) => part.charAt(0).toUpperCase() + part.slice(1))
    .join(" ");
}

function displayActionLabel(action: string) {
  if (!action) return "unassigned";
  return action
    .split("_")
    .filter(Boolean)
    .map((part) => part.charAt(0).toUpperCase() + part.slice(1))
    .join(" ");
}

function expectedActionsForScenario(code: string) {
  if (code === "cascade_failure") return ["restart_service", "restart_db", "failover"];
  if (code === "silent_degradation") return ["scale_cluster", "scale_k8s"];
  if (code === "false_positive_storm") return ["do_nothing", "observe", "validate"];
  return [];
}

export default function RLTrainingPage() {
  const [searchParams] = useSearchParams();
  const [tenantId, setTenantId] = useState(searchParams.get("tenant_id") ?? searchParams.get("tenantId") ?? "default");
  const [limit, setLimit] = useState(Number(searchParams.get("limit") ?? 40));
  const [epochs, setEpochs] = useState(Number(searchParams.get("epochs") ?? 5));
  const [incidentId] = useState(searchParams.get("incident_id") ?? "");
  const [scenarioCode] = useState(searchParams.get("scenario_code") ?? "");
  const [dataset, setDataset] = useState<RLDatasetSample[]>([]);
  const [result, setResult] = useState<RLTrainResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [training, setTraining] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const datasetReward = useMemo(
    () => dataset.reduce((total, sample) => total + sample.reward, 0),
    [dataset],
  );
  const topSample = useMemo(() => [...dataset].sort((a, b) => b.reward - a.reward)[0] ?? null, [dataset]);
  const alignment = useMemo(() => {
    if (!scenarioCode || !topSample) {
      return { label: "Pending", tone: "neutral" as const };
    }
    const expected = expectedActionsForScenario(scenarioCode);
    const topAction = topSample.action.toLowerCase();
    const matched = expected.some((candidate) => topAction.includes(candidate));
    return {
      label: matched ? "Aligned" : "Mismatch",
      tone: matched ? ("stable" as const) : ("watch" as const),
    };
  }, [scenarioCode, topSample]);

  useEffect(() => {
    async function loadPreview() {
      try {
        setLoading(true);
        const preview = await getRLDataset(limit, tenantId.trim() || undefined);
        setDataset(preview.samples);
        setError(null);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Failed to load RL dataset preview");
      } finally {
        setLoading(false);
      }
    }

    void loadPreview();
  }, [limit, tenantId]);

  async function handleTrain() {
    try {
      setTraining(true);
      setError(null);
      const trained = await trainRL({
        tenant_id: tenantId.trim() || undefined,
        limit,
        epochs,
      });
      setResult(trained);
      setDataset(trained.samples);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to train RL model");
    } finally {
      setTraining(false);
    }
  }

  return (
    <div className="space-y-6">
      <Header
        title="RL Training"
        subtitle="Train the RL policy from observed pipeline outputs and observability signals."
      />

      <section className="rounded-2xl border bg-white p-4 shadow-sm">
        <div className="flex flex-wrap items-center gap-2 text-sm text-gray-600">
          <span className="rounded-full border border-slate-200 bg-slate-50 px-3 py-1">
            Prefilled from Forecasting
          </span>
          {incidentId ? (
            <span className="rounded-full border border-slate-200 bg-slate-50 px-3 py-1">
              Incident: {incidentId}
            </span>
          ) : null}
          {scenarioCode ? (
            <span className="rounded-full border border-slate-200 bg-slate-50 px-3 py-1">
              Scenario: {scenarioCode}
            </span>
          ) : null}
          <span className="rounded-full border border-slate-200 bg-slate-50 px-3 py-1">
            Tenant: {tenantId.trim() || "default"}
          </span>
          <span className="rounded-full border border-slate-200 bg-slate-50 px-3 py-1">
            Dataset limit: {limit}
          </span>
          <span className="rounded-full border border-slate-200 bg-slate-50 px-3 py-1">
            Epochs: {epochs}
          </span>
          <span
            className={`rounded-full border px-3 py-1 ${
              alignment.tone === "stable"
                ? "border-emerald-200 bg-emerald-50 text-emerald-700"
                : alignment.tone === "watch"
                  ? "border-amber-200 bg-amber-50 text-amber-700"
                  : "border-slate-200 bg-slate-50 text-slate-600"
            }`}
          >
            Forecast vs top action: {alignment.label}
          </span>
        </div>
      </section>

      <section className="rounded-2xl border bg-white p-5 shadow-sm">
        <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
          <label className="space-y-2 text-sm font-medium text-gray-700">
            <div>Tenant</div>
            <input
              className="w-full rounded-xl border px-3 py-2"
              value={tenantId}
              onChange={(event) => setTenantId(event.target.value)}
              placeholder="default"
            />
          </label>

          <label className="space-y-2 text-sm font-medium text-gray-700">
            <div>Dataset Limit</div>
            <input
              type="number"
              min={1}
              max={500}
              className="w-full rounded-xl border px-3 py-2"
              value={limit}
              onChange={(event) => setLimit(Number(event.target.value) || 1)}
            />
          </label>

          <label className="space-y-2 text-sm font-medium text-gray-700">
            <div>Epochs</div>
            <input
              type="number"
              min={1}
              max={50}
              className="w-full rounded-xl border px-3 py-2"
              value={epochs}
              onChange={(event) => setEpochs(Number(event.target.value) || 1)}
            />
          </label>
        </div>

        <div className="mt-4 flex flex-wrap gap-3">
          <button
            type="button"
            className="rounded-xl border px-4 py-2 text-sm font-medium disabled:opacity-50"
            onClick={handleTrain}
            disabled={training}
          >
            {training ? "Training..." : "Train RL Model"}
          </button>
          <div className="rounded-xl border px-4 py-2 text-sm text-gray-600">
            Preview samples: {loading ? "loading..." : dataset.length}
          </div>
        </div>

        {error && <div className="mt-4 text-sm text-red-600">{error}</div>}
      </section>

      <div className="grid grid-cols-1 gap-6 xl:grid-cols-3">
        <section className="rounded-2xl border bg-white p-5 shadow-sm xl:col-span-2">
          <div className="flex items-center justify-between gap-3">
            <div>
              <h2 className="text-lg font-semibold">Training Summary</h2>
              <p className="text-sm text-gray-500">Shadow-first RL learning from observed outcomes.</p>
            </div>
            <div className="text-right text-sm text-gray-600">
              <div>Dataset reward: {formatReward(datasetReward)}</div>
              <div>Epochs: {epochs}</div>
            </div>
          </div>

          {result ? (
            <div className="mt-4 space-y-4">
              <div className="grid grid-cols-1 gap-3 md:grid-cols-3">
                <div className="rounded-xl border p-3">
                  <div className="text-sm text-gray-500">Status</div>
                  <div className="mt-1 text-lg font-semibold">{result.status}</div>
                </div>
                <div className="rounded-xl border p-3">
                  <div className="text-sm text-gray-500">Dataset Size</div>
                  <div className="mt-1 text-lg font-semibold">{result.dataset_size}</div>
                </div>
                <div className="rounded-xl border p-3">
                  <div className="text-sm text-gray-500">Model Version</div>
                  <div className="mt-1 text-lg font-semibold">{result.model.version}</div>
                </div>
              </div>

              <div className="rounded-xl border p-3">
                <div className="text-sm text-gray-500">Model Metrics</div>
                <pre className="mt-2 overflow-auto rounded-lg bg-gray-50 p-3 text-xs">
                  {JSON.stringify(result.model.metrics, null, 2)}
                </pre>
              </div>

              <div className="rounded-xl border p-3">
                <div className="text-sm text-gray-500">Training History</div>
                <div className="mt-2 space-y-2">
                  {result.history.map((entry) => (
                    <div key={entry.epoch} className="rounded-lg border p-3 text-sm">
                      <div className="font-medium">Epoch {entry.epoch}</div>
                      <div className="mt-1 text-gray-600">
                        Reward {formatReward(entry.reward)} · Mean {formatReward(entry.mean_reward)} · Actions{" "}
                        {entry.action_counts.join(", ")}
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          ) : (
            <div className="mt-4 rounded-xl border border-dashed p-4 text-sm text-gray-500">
              Train the model to see the shadow-first RL results here.
            </div>
          )}
        </section>

        <section className="rounded-2xl border bg-white p-5 shadow-sm">
          <h2 className="text-lg font-semibold">Dataset Preview</h2>
          <p className="text-sm text-gray-500">Observed signals used as the RL training input.</p>
          <div className="mt-4 space-y-3">
            {dataset.slice(0, 6).map((sample, index) => (
              <div key={`${sample.observed_at}-${index}`} className="rounded-xl border p-3 text-sm">
                <div className="font-medium">{sample.action}</div>
                <div className="mt-1 text-gray-600">
                  Reward {formatReward(sample.reward)} · Action ID {sample.action_id}
                </div>
                <div className="mt-1 text-xs text-gray-500">
                  Forecast match: {scenarioCode ? displayScenarioLabel(scenarioCode) : "unassigned"}
                </div>
                <div className="mt-1 text-xs text-gray-500">
                  Top action: {topSample ? displayActionLabel(topSample.action) : "pending"}
                </div>
                <div className="mt-1 text-xs text-gray-500">
                  State features: {(sample.state_features ?? []).slice(0, 4).join(", ") || "n/a"}
                </div>
              </div>
            ))}
            {dataset.length === 0 && (
              <div className="rounded-xl border border-dashed p-4 text-sm text-gray-500">
                No RL dataset samples available yet.
              </div>
            )}
          </div>
        </section>
      </div>
    </div>
  );
}
