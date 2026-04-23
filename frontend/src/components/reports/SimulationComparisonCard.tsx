import type { SimulationCompare } from "../../types/report";

type Props = {
  data: SimulationCompare | null;
};

export default function SimulationComparisonCard({ data }: Props) {
  return (
    <section className="rounded-2xl border bg-white p-5 shadow-sm">
      <h2 className="mb-4 text-lg font-semibold">Policy Comparison</h2>

      {!data ? (
        <div className="text-sm text-gray-500">No comparison loaded.</div>
      ) : (
        <div className="space-y-3">
          <div className="rounded-xl border p-3 text-sm text-gray-700">
            Baseline: {data.baseline.scenario_code} · run {data.baseline.id}
          </div>
          {data.policy && (
            <div className="rounded-xl border p-3 text-sm text-gray-700">
              Policy: {data.policy.scenario_code} · run {data.policy.id}
            </div>
          )}
          {data.delta && (
            <div className="rounded-xl border p-3 text-sm text-gray-700">
              <div>Incident reduction delta: {String(data.delta.incident_reduction ?? "n/a")}</div>
              <div>SLA improvement delta: {String(data.delta.sla_improvement ?? "n/a")}</div>
            </div>
          )}
        </div>
      )}
    </section>
  );
}
