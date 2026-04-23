import type { Pressure } from "../../types/server";

type Props = {
  pressure?: Pressure | null;
};

export default function ServerPressureCard({ pressure }: Props) {
  return (
    <section className="rounded-2xl border bg-white p-4 shadow-sm">
      <h2 className="mb-3 text-lg font-semibold">Incident Pressure</h2>
      {!pressure ? (
        <div className="text-sm text-gray-500">No pressure data available.</div>
      ) : (
        <div className="grid grid-cols-2 gap-3 text-sm">
          <div className="rounded-xl border p-3">
            <div className="text-gray-500">Active incidents</div>
            <div className="mt-1 text-xl font-semibold">{pressure.pressure_count}</div>
          </div>
          <div className="rounded-xl border p-3">
            <div className="text-gray-500">Pressure score</div>
            <div className="mt-1 text-xl font-semibold">{pressure.pressure_score}</div>
          </div>
          <div className="rounded-xl border p-3">
            <div className="text-gray-500">P1 count</div>
            <div className="mt-1 text-xl font-semibold">{pressure.p1_count}</div>
          </div>
          <div className="rounded-xl border p-3">
            <div className="text-gray-500">P2 count</div>
            <div className="mt-1 text-xl font-semibold">{pressure.p2_count}</div>
          </div>
        </div>
      )}
    </section>
  );
}

