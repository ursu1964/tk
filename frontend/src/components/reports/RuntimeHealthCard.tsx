import type { RuntimeHealth } from "../../types/report";

type Props = {
  data: RuntimeHealth | null;
};

export default function RuntimeHealthCard({ data }: Props) {
  if (!data) {
    return (
      <section className="rounded-2xl border bg-white p-5 shadow-sm">
        <h2 className="mb-4 text-lg font-semibold">Runtime Health</h2>
        <div className="text-sm text-gray-500">No runtime health data available.</div>
      </section>
    );
  }

  const overallState = data.live && data.ready && data.db_ok && data.provider_ok ? "healthy" : "needs attention";
  const practicalEffect = data.ready && data.db_ok && data.provider_ok
    ? "The runtime can keep serving requests, so the reporting and control layers should stay usable."
    : "One or more core dependencies are not ready, so the reporting flow may be partially blocked or degraded.";

  return (
    <section className="rounded-2xl border bg-white p-5 shadow-sm">
      <h2 className="mb-4 text-lg font-semibold">Runtime Health</h2>
      <div className="rounded-xl border bg-[var(--surface-soft)] p-3 text-sm text-[var(--text-muted)]">
        <div className="font-semibold text-[var(--text)]">What this means</div>
        <div className="mt-1">The runtime is currently {overallState}.</div>
        <div className="mt-1">{practicalEffect}</div>
      </div>
      <div className="grid grid-cols-2 gap-3">
        <div className="rounded-xl border p-3">Live: {data.live ? "Yes" : "No"}</div>
        <div className="rounded-xl border p-3">Ready: {data.ready ? "Yes" : "No"}</div>
        <div className="rounded-xl border p-3">DB: {data.db_ok ? "OK" : "Fail"}</div>
        <div className="rounded-xl border p-3">Provider: {data.provider_ok ? "OK" : "Fail"}</div>
      </div>
      <div className="mt-4 space-y-2">
        {data.details.map((item) => (
          <div key={item} className="rounded-xl border p-3 text-sm text-gray-700">
            {item}
          </div>
        ))}
      </div>
    </section>
  );
}
