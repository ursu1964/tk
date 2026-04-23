import type { ProductionVerification } from "../../types/report";

type Props = {
  data: ProductionVerification | null;
};

export default function ProductionVerificationCard({ data }: Props) {
  return (
    <section className="rounded-2xl border bg-white p-5 shadow-sm">
      <h2 className="mb-4 text-lg font-semibold">Production Verification</h2>

      {!data ? (
        <div className="text-sm text-gray-500">No production verification data available.</div>
      ) : (
        <>
          <div className="mb-3 flex flex-wrap items-center gap-2 text-sm font-medium text-gray-600">
            <span>Overall: {data.overall_status}</span>
            <span>· Ready: {data.ready ? "Yes" : "No"}</span>
            <span
              className={`rounded-full px-2 py-0.5 text-xs font-semibold ${
                data.release_gate_decision === "ALLOW"
                  ? "bg-emerald-100 text-emerald-700"
                  : "bg-red-100 text-red-700"
              }`}
            >
              Release gate: {data.release_gate_decision}
            </span>
          </div>
          <div className="grid grid-cols-1 gap-3 md:grid-cols-3">
            <div className="rounded-xl border p-3 text-sm">
              <div className="text-gray-500">Deployment</div>
              <div className="mt-1 font-semibold">{data.deployment_readiness.overall_status}</div>
            </div>
            <div className="rounded-xl border p-3 text-sm">
              <div className="text-gray-500">Runtime</div>
              <div className="mt-1 font-semibold">{data.runtime_health.ready ? "ready" : "not ready"}</div>
            </div>
            <div className="rounded-xl border p-3 text-sm">
              <div className="text-gray-500">Observability</div>
              <div className="mt-1 font-semibold">{data.observability.ready ? "ready" : "not ready"}</div>
              <div className="mt-1 text-gray-600">
                Prometheus {data.observability.prometheus.ready ? "ready" : "not ready"} · Grafana {data.observability.dashboard.dashboard_ready ? "ready" : "not ready"}
              </div>
            </div>
          </div>

          <div className="mt-4 space-y-2">
            {data.checks.map((check) => (
              <div key={check} className="rounded-xl border p-3 text-sm text-gray-700">
                {check}
              </div>
            ))}
          </div>
        </>
      )}
    </section>
  );
}
