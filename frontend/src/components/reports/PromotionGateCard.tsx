import type { PromotionGate } from "../../types/report";

type Props = {
  data: PromotionGate | null;
};

export default function PromotionGateCard({ data }: Props) {
  return (
    <section className="rounded-2xl border bg-white p-5 shadow-sm">
      <h2 className="mb-4 text-lg font-semibold">Controlled Promotion Gate</h2>

      {!data ? (
        <div className="text-sm text-gray-500">No promotion gate data available.</div>
      ) : (
        <>
          <div className="mb-3 flex flex-wrap items-center gap-2 text-sm font-medium text-gray-600">
            <span>Overall: {data.overall_status}</span>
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

          <div className="grid grid-cols-1 gap-3 md:grid-cols-2 xl:grid-cols-3">
            <div className="rounded-xl border p-3 text-sm">
              <div className="text-gray-500">Deployment</div>
              <div className="mt-1 font-semibold">{data.deployment_readiness.release_gate_decision}</div>
            </div>
            <div className="rounded-xl border p-3 text-sm">
              <div className="text-gray-500">Observability</div>
              <div className="mt-1 font-semibold">{data.observability.ready ? "ready" : "not ready"}</div>
            </div>
            <div className="rounded-xl border p-3 text-sm">
              <div className="text-gray-500">Production Verification</div>
              <div className="mt-1 font-semibold">{data.production_verification.release_gate_decision}</div>
            </div>
            <div className="rounded-xl border p-3 text-sm">
              <div className="text-gray-500">Live Rollout Proof</div>
              <div className="mt-1 font-semibold">{data.live_rollout_proof.release_gate_decision}</div>
            </div>
            <div className="rounded-xl border p-3 text-sm">
              <div className="text-gray-500">Shadow Mode</div>
              <div className="mt-1 font-semibold">{data.shadow_status.release_gate_ready ? "ready" : "monitoring"}</div>
            </div>
            <div className="rounded-xl border p-3 text-sm">
              <div className="text-gray-500">Boundary</div>
              <div className="mt-1 font-semibold">{data.promotion_boundary}</div>
            </div>
          </div>

          <div className="mt-4 space-y-2">
            {data.checks.map((check) => (
              <div key={check} className="rounded-xl border p-3 text-sm text-gray-700">
                {check}
              </div>
            ))}
          </div>

          {data.blocking_checks.length > 0 && (
            <div className="mt-4 rounded-xl border border-red-200 bg-red-50 p-3 text-sm text-red-800">
              Blocking checks: {data.blocking_checks.join(" · ")}
            </div>
          )}
        </>
      )}
    </section>
  );
}
