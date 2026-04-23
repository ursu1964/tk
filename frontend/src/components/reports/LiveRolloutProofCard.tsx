import type { LiveRolloutProof } from "../../types/report";

type Props = {
  data: LiveRolloutProof | null;
};

export default function LiveRolloutProofCard({ data }: Props) {
  return (
    <section className="rounded-2xl border bg-white p-5 shadow-sm">
      <h2 className="mb-4 text-lg font-semibold">Live Rollout Proof</h2>

      {!data ? (
        <div className="text-sm text-gray-500">No live rollout proof data available.</div>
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

          <div className="grid grid-cols-1 gap-3 md:grid-cols-2">
            <div className="rounded-xl border p-3 text-sm">
              <div className="text-gray-500">Smoke</div>
              <div className="mt-1 font-semibold">{data.smoke.approved ? "approved" : "rejected"}</div>
              <div className="mt-2 text-gray-600">error rate {data.smoke.error_rate}</div>
              <div className="text-gray-600">{data.smoke.message}</div>
            </div>
            <div className="rounded-xl border p-3 text-sm">
              <div className="text-gray-500">Rollback</div>
              <div className="mt-1 font-semibold">{data.rollback.success ? "verified" : "failed"}</div>
              <div className="mt-2 text-gray-600">{data.rollback.message}</div>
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
