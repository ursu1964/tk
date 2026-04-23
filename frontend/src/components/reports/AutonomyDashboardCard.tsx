import type { AutonomyDashboard } from "../../types/report";

type Props = {
  data: AutonomyDashboard | null;
  liveEvent?: string | null;
};

export default function AutonomyDashboardCard({ data, liveEvent }: Props) {
  if (!data) {
    return (
      <section className="rounded-2xl border bg-white p-5 shadow-sm">
        <h2 className="mb-4 text-lg font-semibold">Autonomy Dashboard</h2>
        <div className="text-sm text-gray-500">No autonomy context loaded.</div>
      </section>
    );
  }

  return (
    <section className="rounded-2xl border bg-white p-5 shadow-sm">
      <h2 className="mb-4 text-lg font-semibold">Autonomy Dashboard</h2>
      <div className="mb-4 rounded-xl border border-dashed border-slate-300 bg-slate-50 px-3 py-2 text-xs uppercase tracking-wide text-slate-500">
        Live updates: {liveEvent ?? "waiting for /runtime/events/ws"}
      </div>
      <div className="mb-4 rounded-xl border bg-[var(--surface-soft)] p-3 text-sm text-[var(--text-muted)]">
        <div className="font-semibold text-[var(--text)]">What this means</div>
        <div className="mt-1">
          This dashboard shows the current decision context the autonomy layer is using. Pressure, chaos, and readiness tell you whether
          the system is calm enough to act automatically.
        </div>
        <div className="mt-1">
          If readiness is off or pressure is high, the autonomy layer should be more conservative and the operator should review the
          recommendation carefully.
        </div>
      </div>

      <div className="grid grid-cols-2 gap-3 md:grid-cols-3">
        <div className="rounded-xl border p-3">
          <div className="text-sm text-gray-500">Zone</div>
          <div className="mt-1 text-lg font-semibold">{data.context.zone}</div>
        </div>
        <div className="rounded-xl border p-3">
          <div className="text-sm text-gray-500">Pressure</div>
          <div className="mt-1 text-lg font-semibold">{data.context.pressure}</div>
        </div>
        <div className="rounded-xl border p-3">
          <div className="text-sm text-gray-500">Chaos</div>
          <div className="mt-1 text-lg font-semibold">{data.context.chaos_score}</div>
        </div>
        <div className="rounded-xl border p-3">
          <div className="text-sm text-gray-500">Instability</div>
          <div className="mt-1 text-lg font-semibold">{data.context.instability}</div>
        </div>
        <div className="rounded-xl border p-3">
          <div className="text-sm text-gray-500">Ready</div>
          <div className="mt-1 text-lg font-semibold">{data.context.ready ? "Yes" : "No"}</div>
        </div>
        <div className="rounded-xl border p-3">
          <div className="text-sm text-gray-500">Worker</div>
          <div className="mt-1 text-lg font-semibold">{data.context.worker_enabled ? "On" : "Off"}</div>
        </div>
      </div>

      <div className="mt-4 rounded-xl border p-3 text-sm text-gray-700">
        {data.context.summary}
      </div>

      <div className="mt-4 space-y-3">
        {data.decisions.map((decision) => (
          <div key={decision.action} className="rounded-xl border p-3">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div className="font-medium">{decision.label}</div>
              <div className="text-sm text-gray-500">
                {decision.risk} risk · {decision.status}
              </div>
            </div>
            <div className="mt-1 text-xs text-gray-500">
              Rank {decision.rank ?? "n/a"}
              {typeof decision.score === "number" ? ` · score ${decision.score}` : ""}
            </div>
            <div className="mt-2 text-sm text-gray-700">{decision.reason}</div>
          </div>
        ))}
      </div>

      <div className="mt-4 space-y-2">
        {data.summary.map((item) => (
          <div key={item} className="rounded-xl border p-3 text-sm text-gray-700">
            {item}
          </div>
        ))}
      </div>
    </section>
  );
}
