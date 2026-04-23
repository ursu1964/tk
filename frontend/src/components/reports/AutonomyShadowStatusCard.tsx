import type { AutonomyShadowStatus } from "../../types/report";

type Props = {
  data: AutonomyShadowStatus | null;
};

export default function AutonomyShadowStatusCard({ data }: Props) {
  if (!data) {
    return (
      <section className="rounded-2xl border bg-white p-5 shadow-sm">
        <h2 className="mb-4 text-lg font-semibold">Shadow Mode Status</h2>
        <div className="text-sm text-gray-500">No shadow-mode metrics loaded.</div>
      </section>
    );
  }

  return (
    <section className="rounded-2xl border bg-white p-5 shadow-sm">
      <h2 className="mb-4 text-lg font-semibold">Shadow Mode Status</h2>
      <div className="mb-4 rounded-xl border bg-[var(--surface-soft)] p-3 text-sm text-[var(--text-muted)]">
        <div className="font-semibold text-[var(--text)]">What this means</div>
        <div className="mt-1">
          Shadow mode lets the autonomy layer make recommendations without fully taking over. It is a safe way to measure readiness
          before turning the system live.
        </div>
      </div>

      <div className="grid grid-cols-2 gap-3 md:grid-cols-3">
        <div className="rounded-xl border p-3">
          <div className="text-sm text-gray-500">Mode</div>
          <div className="mt-1 text-lg font-semibold">{data.shadow_mode ? "Shadow" : "Live"}</div>
        </div>
        <div className="rounded-xl border p-3">
          <div className="text-sm text-gray-500">Gate</div>
          <div className="mt-1 text-lg font-semibold">{data.gate_status}</div>
        </div>
        <div className="rounded-xl border p-3">
          <div className="text-sm text-gray-500">Ready</div>
          <div className="mt-1 text-lg font-semibold">{data.release_gate_ready ? "Yes" : "No"}</div>
        </div>
        <div className="rounded-xl border p-3">
          <div className="text-sm text-gray-500">Decisions</div>
          <div className="mt-1 text-lg font-semibold">{data.decision_count}</div>
        </div>
        <div className="rounded-xl border p-3">
          <div className="text-sm text-gray-500">Approval Rate</div>
          <div className="mt-1 text-lg font-semibold">{Math.round(data.approval_rate * 100)}%</div>
        </div>
        <div className="rounded-xl border p-3">
          <div className="text-sm text-gray-500">Block Rate</div>
          <div className="mt-1 text-lg font-semibold">{Math.round(data.block_rate * 100)}%</div>
        </div>
      </div>

      <div className="mt-4 rounded-xl border p-3 text-sm text-gray-700">{data.gate_reason}</div>

      <div className="mt-4 space-y-2">
        {data.recent_decisions.slice(0, 5).map((decision) => (
          <div key={decision.id} className="rounded-xl border p-3 text-sm">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div className="font-medium">{decision.action}</div>
              <div className="text-gray-500">
                {decision.decision_kind} · {decision.status}
              </div>
            </div>
            <div className="mt-1 text-gray-600">
              score {decision.score.toFixed(2)} · confidence {decision.confidence.toFixed(2)} · {decision.reason}
            </div>
          </div>
        ))}
      </div>
    </section>
  );
}
