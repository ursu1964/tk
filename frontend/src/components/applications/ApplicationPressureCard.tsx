import type { Pressure } from "../../types/application";

type Props = {
  pressure?: Pressure | null;
};

export default function ApplicationPressureCard({ pressure }: Props) {
  const summary = !pressure
    ? "No pressure data is available for this application yet."
    : pressure.pressure_score >= 75
      ? "This application is under strong pressure and is more likely to be involved in a live incident path."
      : pressure.pressure_score >= 40
        ? "This application is under moderate pressure and should be watched for spillover."
        : "This application looks relatively calm compared with hotter parts of the estate.";

  return (
    <section className="rounded-2xl border bg-white p-4 shadow-sm">
      <h2 className="mb-3 text-lg font-semibold">Incident Pressure</h2>
      <div className="mb-3 rounded-xl border bg-[var(--surface-soft)] p-3 text-sm text-[var(--text-muted)]">
        <div className="font-semibold text-[var(--text)]">What this means</div>
        <div className="mt-1">{summary}</div>
        {pressure ? (
          <div className="mt-1">
            More active incidents, more P1/P2 tickets, and a higher pressure score usually mean this app is part of a wider incident
            pattern and may need faster attention.
          </div>
        ) : null}
      </div>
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
