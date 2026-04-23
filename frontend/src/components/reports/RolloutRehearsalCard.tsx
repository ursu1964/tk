import type { RolloutRehearsal } from "../../types/report";

type Props = {
  data: RolloutRehearsal | null;
};

export default function RolloutRehearsalCard({ data }: Props) {
  return (
    <section className="rounded-2xl border bg-white p-5 shadow-sm">
      <h2 className="mb-4 text-lg font-semibold">Rollout Rehearsal</h2>

      {!data ? (
        <div className="text-sm text-gray-500">No rollout rehearsal data available.</div>
      ) : (
        <>
          <div className="mb-3 text-sm font-medium text-gray-600">
            Overall: {data.overall_status} · Ready: {data.ready ? "Yes" : "No"}
          </div>
          <div className="rounded-xl border p-3 text-sm text-gray-700">
            Manifest: {data.manifest_path}
          </div>

          <div className="mt-4 grid grid-cols-1 gap-3 md:grid-cols-2">
            <div className="rounded-xl border p-3 text-sm">
              <div className="text-gray-500">Canary</div>
              <div className="mt-1 font-semibold">{data.canary.ready ? "ready" : "not ready"}</div>
              <div className="mt-2 text-gray-600">subset ratio {data.canary.subset_ratio}</div>
              <div className="text-gray-600">expected error rate {data.canary.expected_error_rate}</div>
            </div>
            <div className="rounded-xl border p-3 text-sm">
              <div className="text-gray-500">Rollback</div>
              <div className="mt-1 font-semibold">{data.rollback.ready ? "ready" : "not ready"}</div>
              <div className="mt-2 text-gray-600">{data.rollback.rollback_command}</div>
            </div>
          </div>

          <div className="mt-4 space-y-2">
            {data.checks.map((check) => (
              <div key={check} className="rounded-xl border p-3 text-sm text-gray-700">
                {check}
              </div>
            ))}
            {data.canary.checks.map((check) => (
              <div key={check} className="rounded-xl border border-emerald-300 bg-emerald-50 p-3 text-sm text-emerald-900">
                Canary: {check}
              </div>
            ))}
            {data.rollback.checks.map((check) => (
              <div key={check} className="rounded-xl border border-indigo-300 bg-indigo-50 p-3 text-sm text-indigo-900">
                Rollback: {check}
              </div>
            ))}
            {data.missing_checks.map((check) => (
              <div key={check} className="rounded-xl border border-amber-300 bg-amber-50 p-3 text-sm text-amber-900">
                {check}
              </div>
            ))}
            {data.canary.missing_checks.map((check) => (
              <div key={check} className="rounded-xl border border-amber-300 bg-amber-50 p-3 text-sm text-amber-900">
                Canary: {check}
              </div>
            ))}
            {data.rollback.missing_checks.map((check) => (
              <div key={check} className="rounded-xl border border-amber-300 bg-amber-50 p-3 text-sm text-amber-900">
                Rollback: {check}
              </div>
            ))}
          </div>
        </>
      )}
    </section>
  );
}
