import type { SimulationRun } from "../../types/report";

type Props = {
  data: SimulationRun | null;
};

export default function DigitalTwinDashboardCard({ data }: Props) {
  return (
    <section className="rounded-2xl border bg-white p-5 shadow-sm">
      <h2 className="mb-4 text-lg font-semibold">Digital Twin Dashboard</h2>

      {!data ? (
        <div className="text-sm text-gray-500">No simulation run loaded.</div>
      ) : (
        <div className="space-y-4">
          <div className="grid grid-cols-2 gap-3 md:grid-cols-3">
            <div className="rounded-xl border p-3">
              <div className="text-sm text-gray-500">Scenario</div>
              <div className="mt-1 font-semibold">{data.scenario_code}</div>
            </div>
            <div className="rounded-xl border p-3">
              <div className="text-sm text-gray-500">Steps</div>
              <div className="mt-1 font-semibold">{data.steps}</div>
            </div>
            <div className="rounded-xl border p-3">
              <div className="text-sm text-gray-500">Chaos</div>
              <div className="mt-1 font-semibold">{data.chaos_intensity}</div>
            </div>
          </div>

          <div className="rounded-xl border p-3 text-sm text-gray-700">
            Incident reduction: {String((data.metrics as Record<string, unknown>).incident_reduction ?? "n/a")} ·
            SLA improvement: {String((data.metrics as Record<string, unknown>).sla_improvement ?? "n/a")}
          </div>

          <div className="space-y-2">
            {data.history.slice(-5).map((item, index) => (
              <div key={index} className="rounded-xl border p-3 text-sm text-gray-700">
                Tick {String(item.tick ?? index)} · pressure {String((item.metrics as Record<string, unknown>)["pressure"] ?? "n/a")} ·
                incidents {Array.isArray(item.incidents) ? item.incidents.length : 0}
              </div>
            ))}
          </div>
        </div>
      )}
    </section>
  );
}
