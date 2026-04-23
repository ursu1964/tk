import type { ObservabilityStatus } from "../../types/analytics";

type Props = {
  data: ObservabilityStatus | null;
};

export default function ObservabilityStatusCard({ data }: Props) {
  if (!data) {
    return (
      <section className="rounded-2xl border bg-white p-5 shadow-sm">
        <h2 className="mb-4 text-lg font-semibold">System Health</h2>
        <div className="text-sm text-gray-500">No observability data available.</div>
      </section>
    );
  }

  return (
    <section className="rounded-2xl border bg-white p-5 shadow-sm">
      <h2 className="mb-4 text-lg font-semibold">System Health</h2>
      <div className="grid grid-cols-2 gap-3 md:grid-cols-4">
        <div className="rounded-xl border p-3">
          <div className="text-sm text-gray-500">Anomaly</div>
          <div className="mt-1 text-xl font-semibold">{data.anomaly.toFixed(2)}</div>
        </div>
        <div className="rounded-xl border p-3">
          <div className="text-sm text-gray-500">Volatility</div>
          <div className="mt-1 text-xl font-semibold">{data.volatility.toFixed(2)}</div>
        </div>
        <div className="rounded-xl border p-3">
          <div className="text-sm text-gray-500">Instability</div>
          <div className="mt-1 text-xl font-semibold">{data.instability.toFixed(2)}</div>
        </div>
        <div className="rounded-xl border p-3">
          <div className="text-sm text-gray-500">Chaos</div>
          <div className="mt-1 text-xl font-semibold">{data.chaos.toFixed(2)}</div>
        </div>
      </div>

      {data.observability_context ? (
        <div className="mt-4 rounded-xl border p-3 text-sm text-gray-700">
          <div className="font-medium text-gray-900">Observability context</div>
          <div className="mt-1">
            Source: {data.observability_context.source_system ?? data.observability_context.source ?? "local"}
            {data.observability_context.available ? " · live metrics available" : " · live metrics unavailable"}
          </div>
          {data.observability_context.summary ? <div className="mt-1">{data.observability_context.summary}</div> : null}
          {data.observability_context.business_effect ? <div className="mt-1 text-gray-600">{data.observability_context.business_effect}</div> : null}
        </div>
      ) : null}

      {typeof data.local_chaos === "number" ? (
        <div className="mt-4 rounded-xl border p-3 text-sm text-gray-700">
          Local chaos: {data.local_chaos.toFixed(2)}
          {typeof data.live_chaos === "number" ? ` · Live chaos: ${data.live_chaos.toFixed(2)}` : ""}
          {data.prometheus_ok ? " · Prometheus connected" : " · Prometheus unavailable"}
        </div>
      ) : null}

      {data.active_alerts ? (
        <div className="mt-3 rounded-xl border p-3 text-sm text-gray-700">
          Active alerts: {data.active_alerts.active} · Firing: {data.active_alerts.firing} · Source: {data.active_alerts.source}
        </div>
      ) : null}

      <div className="mt-4 space-y-2">
        <div className="rounded-xl border p-3 text-sm text-gray-700">
          Latest pressure: {data.latest_pressure.toFixed(2)}
        </div>
        <div className="rounded-xl border p-3 text-sm text-gray-700">
          Available metrics: {data.metrics_available.join(", ") || "none"}
        </div>
        {data.topology ? (
          <div className="rounded-xl border p-3 text-sm text-gray-700">
            Topology nodes: {data.topology.node_count} · edges: {data.topology.edge_count} · system chaos: {data.topology.system_chaos.toFixed(2)}
          </div>
        ) : null}
        {data.topology?.critical_nodes?.length ? (
          <div className="rounded-xl border p-3 text-sm text-gray-700">
            Critical nodes:{" "}
            {data.topology.critical_nodes
              .slice(0, 3)
              .map((node) => `${node.node} (${node.effective_chaos.toFixed(2)})`)
              .join(", ")}
          </div>
        ) : null}
        {data.topology_intelligence?.best_interventions?.length ? (
          <div className="rounded-xl border p-3 text-sm text-gray-700">
            Best interventions:{" "}
            {data.topology_intelligence.best_interventions
              .slice(0, 3)
              .map((item) => `${item.node} (${item.intervention_score.toFixed(2)})`)
              .join(", ")}
          </div>
        ) : null}
      </div>
    </section>
  );
}
