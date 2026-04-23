import type { TopologySummary } from "../../types/topology";

function colorFor(value: number) {
  if (value >= 0.75) return "bg-red-500";
  if (value >= 0.45) return "bg-amber-400";
  return "bg-blue-400";
}

export default function TopologyHeatmap({ summary }: { summary: TopologySummary | null }) {
  if (!summary) return null;

  const entries = Object.entries(summary.effective_chaos)
    .map(([node, value]) => ({
      node,
      value,
    }))
    .sort((a, b) => b.value - a.value)
    .slice(0, 8);

  return (
    <div className="rounded-2xl border bg-white p-4 shadow-sm">
      <div className="mb-3">
        <h3 className="text-lg font-semibold">Intensity Heatmap</h3>
        <p className="text-sm text-gray-500">Top nodes ranked by effective chaos and pressure.</p>
      </div>
      <div className="space-y-3">
        {entries.map((entry) => (
          <div key={entry.node} className="space-y-1">
            <div className="flex items-center justify-between text-sm">
              <span className="font-medium text-slate-800">{entry.node}</span>
              <span className="text-slate-500">{entry.value.toFixed(2)}</span>
            </div>
            <div className="h-3 rounded-full bg-slate-100">
              <div
                className={`h-3 rounded-full ${colorFor(entry.value)}`}
                style={{ width: `${Math.max(6, Math.min(100, entry.value * 100))}%` }}
              />
            </div>
          </div>
        ))}
      </div>
      <div className="mt-4 grid grid-cols-3 gap-2 text-xs uppercase tracking-wide text-slate-500">
        <div className="rounded-lg bg-slate-50 px-2 py-1 text-center">Low</div>
        <div className="rounded-lg bg-slate-50 px-2 py-1 text-center">Medium</div>
        <div className="rounded-lg bg-slate-50 px-2 py-1 text-center">High</div>
      </div>
    </div>
  );
}
