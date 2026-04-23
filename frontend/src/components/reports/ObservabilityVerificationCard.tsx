import type { ObservabilityVerification } from "../../types/report";

type Props = {
  data: ObservabilityVerification | null;
};

export default function ObservabilityVerificationCard({ data }: Props) {
  return (
    <section className="rounded-2xl border bg-white p-5 shadow-sm">
      <h2 className="mb-4 text-lg font-semibold">Observability Verification</h2>

      {!data ? (
        <div className="text-sm text-gray-500">No observability verification data available.</div>
      ) : (
        <>
          <div className="mb-3 text-sm font-medium text-gray-600">
            Overall: {data.overall_status} · Ready: {data.ready ? "Yes" : "No"}
          </div>

          <div className="grid grid-cols-1 gap-3 md:grid-cols-3">
            <div className="rounded-xl border p-3 text-sm">
              <div className="text-gray-500">Prometheus</div>
              <div className="mt-1 font-semibold">{data.prometheus.ready ? "ready" : "not ready"}</div>
            </div>
            <div className="rounded-xl border p-3 text-sm">
              <div className="text-gray-500">Grafana Dashboard</div>
              <div className="mt-1 font-semibold">{data.dashboard.dashboard_ready ? "ready" : "not ready"}</div>
              <div className="mt-1 text-gray-600">{data.dashboard.dashboard_path}</div>
            </div>
            <div className="rounded-xl border p-3 text-sm">
              <div className="text-gray-500">Alerts</div>
              <div className="mt-1 font-semibold">{data.alerts.alerts_ready ? "ready" : "not ready"}</div>
            </div>
          </div>

          <div className="mt-4 space-y-2">
            {data.checks.map((check) => (
              <div key={check} className="rounded-xl border p-3 text-sm text-gray-700">
                {check}
              </div>
            ))}
            <div className="rounded-xl border p-3 text-sm text-gray-700">
              Prometheus alerts: active {data.alerts.prometheus_alerts.active} · firing {data.alerts.prometheus_alerts.firing}
            </div>
          </div>
        </>
      )}
    </section>
  );
}
