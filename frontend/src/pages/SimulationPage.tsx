import { useState } from "react";
import { runSimulation, testSimulationPolicy } from "../api/reports";
import Header from "../components/layout/Header";
import type { SimulationPolicyTest, SimulationRun, SimulationRunRequest } from "../types/report";

const defaultRequest: SimulationRunRequest = {
  scenario_code: "p1_outage",
  steps: 10,
  chaos_intensity: 0.5,
};

export default function SimulationPage() {
  const [request, setRequest] = useState<SimulationRunRequest>(defaultRequest);
  const [runResult, setRunResult] = useState<SimulationRun | null>(null);
  const [policyResult, setPolicyResult] = useState<SimulationPolicyTest | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleRunSimulation() {
    try {
      setLoading(true);
      setError(null);
      const result = await runSimulation(request);
      setRunResult(result);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to run simulation");
    } finally {
      setLoading(false);
    }
  }

  async function handleTestPolicy() {
    try {
      setLoading(true);
      setError(null);
      const result = await testSimulationPolicy(request);
      setPolicyResult(result);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to test policy");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="space-y-6">
      <Header
        title="Simulation"
        subtitle="Lightweight digital twin for scenario testing and policy validation."
      />

      <section className="rounded-2xl border bg-white p-5 shadow-sm">
        <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
          <label className="space-y-2 text-sm font-medium text-gray-700">
            <div>Scenario</div>
            <select
              className="w-full rounded-xl border px-3 py-2"
              value={request.scenario_code}
              onChange={(event) =>
                setRequest((current) => ({ ...current, scenario_code: event.target.value }))
              }
            >
              <option value="p1_outage">p1_outage</option>
              <option value="degradation">degradation</option>
              <option value="event_storm">event_storm</option>
              <option value="dependency_break">dependency_break</option>
              <option value="load_spike">load_spike</option>
            </select>
          </label>

          <label className="space-y-2 text-sm font-medium text-gray-700">
            <div>Steps</div>
            <input
              type="number"
              min={1}
              max={200}
              className="w-full rounded-xl border px-3 py-2"
              value={request.steps}
              onChange={(event) =>
                setRequest((current) => ({ ...current, steps: Number(event.target.value) || 1 }))
              }
            />
          </label>

          <label className="space-y-2 text-sm font-medium text-gray-700">
            <div>Chaos Intensity</div>
            <input
              type="number"
              min={0}
              max={1}
              step={0.1}
              className="w-full rounded-xl border px-3 py-2"
              value={request.chaos_intensity}
              onChange={(event) =>
                setRequest((current) => ({
                  ...current,
                  chaos_intensity: Number(event.target.value) || 0,
                }))
              }
            />
          </label>
        </div>

        <div className="mt-4 flex flex-wrap gap-3">
          <button
            type="button"
            className="rounded-xl border px-4 py-2 text-sm font-medium disabled:opacity-50"
            onClick={handleRunSimulation}
            disabled={loading}
          >
            Run Simulation
          </button>
          <button
            type="button"
            className="rounded-xl border px-4 py-2 text-sm font-medium disabled:opacity-50"
            onClick={handleTestPolicy}
            disabled={loading}
          >
            Test Policy
          </button>
        </div>

        {error && <div className="mt-4 text-sm text-red-600">{error}</div>}
      </section>

      {runResult && (
        <section className="rounded-2xl border bg-white p-5 shadow-sm">
          <h2 className="mb-4 text-lg font-semibold">Simulation Results</h2>

          <div className="grid grid-cols-2 gap-3 md:grid-cols-4">
            <div className="rounded-xl border p-3">
              <div className="text-sm text-gray-500">Incident Reduction</div>
              <div className="mt-1 text-lg font-semibold">
                {String(runResult.metrics.incident_reduction ?? "n/a")}
              </div>
            </div>
            <div className="rounded-xl border p-3">
              <div className="text-sm text-gray-500">SLA Improvement</div>
              <div className="mt-1 text-lg font-semibold">
                {String(runResult.metrics.sla_improvement ?? "n/a")}
              </div>
            </div>
            <div className="rounded-xl border p-3">
              <div className="text-sm text-gray-500">Peak</div>
              <div className="mt-1 text-lg font-semibold">
                {String(runResult.metrics.peak ?? "n/a")}
              </div>
            </div>
            <div className="rounded-xl border p-3">
              <div className="text-sm text-gray-500">Total Incidents</div>
              <div className="mt-1 text-lg font-semibold">
                {String(runResult.metrics.total_incidents ?? "n/a")}
              </div>
            </div>
          </div>

          <div className="mt-4 space-y-2">
            {runResult.history.slice(0, 12).map((step, index) => {
              const snapshot = step as {
                incidents?: unknown[];
                metrics?: { chaos_score?: number };
              };

              return (
                <div key={String(index)} className="rounded-xl border p-3 text-sm">
                  <div className="font-medium">Step {index + 1}</div>
                  <div className="mt-1 text-gray-600">
                    Incidents {String(snapshot.incidents?.length ?? "n/a")} · Chaos{" "}
                    {String(snapshot.metrics?.chaos_score ?? "n/a")}
                  </div>
                </div>
              );
            })}
          </div>
        </section>
      )}

      {policyResult && (
        <section className="rounded-2xl border bg-white p-5 shadow-sm">
          <h2 className="mb-4 text-lg font-semibold">Policy Test</h2>
          <div className="grid grid-cols-2 gap-3 md:grid-cols-3">
            <div className="rounded-xl border p-3">
              <div className="text-sm text-gray-500">Incident Reduction</div>
              <div className="mt-1 text-lg font-semibold">
                {String(policyResult.metrics.incident_reduction ?? "n/a")}
              </div>
            </div>
            <div className="rounded-xl border p-3">
              <div className="text-sm text-gray-500">SLA Improvement</div>
              <div className="mt-1 text-lg font-semibold">
                {String(policyResult.metrics.sla_improvement ?? "n/a")}
              </div>
            </div>
            <div className="rounded-xl border p-3">
              <div className="text-sm text-gray-500">False Actions</div>
              <div className="mt-1 text-lg font-semibold">
                {String(policyResult.metrics.false_actions ?? "n/a")}
              </div>
            </div>
          </div>

          <div className="mt-4 rounded-xl border p-3">
            <div className="text-sm text-gray-500">Runbook Feedback</div>
            <div className="mt-1 text-sm text-gray-700">
              {JSON.stringify(policyResult.runbook_feedback)}
            </div>
          </div>
        </section>
      )}
    </div>
  );
}
