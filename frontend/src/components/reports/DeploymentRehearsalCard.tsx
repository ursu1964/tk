import type { DeploymentRehearsal } from "../../types/report";

type Props = {
  data: DeploymentRehearsal | null;
};

export default function DeploymentRehearsalCard({ data }: Props) {
  return (
    <section className="rounded-2xl border bg-white p-5 shadow-sm">
      <h2 className="mb-4 text-lg font-semibold">Deployment Rehearsal</h2>

      {!data ? (
        <div className="text-sm text-gray-500">No deployment rehearsal data available.</div>
      ) : (
        <>
          <div className="mb-3 rounded-xl border bg-[var(--surface-soft)] p-3 text-sm text-[var(--text-muted)]">
            <div className="font-semibold text-[var(--text)]">What this means</div>
            <div className="mt-1">
              A rehearsal answers a simple question: if we deployed now, would the rollout behave the way we expect or would it need
              more work first?
            </div>
          </div>
          <div className="mb-3 text-sm font-medium text-gray-600">
            Overall: {data.overall_status} · Ready: {data.ready ? "Yes" : "No"}
          </div>
          <div className="rounded-xl border p-3 text-sm text-gray-700">
            Manifest: {data.manifest_path}
          </div>
          <div className="mt-4 space-y-2">
            {data.checks.map((check) => (
              <div key={check} className="rounded-xl border p-3 text-sm text-gray-700">
                {check}
              </div>
            ))}
            {data.missing_checks.map((check) => (
              <div key={check} className="rounded-xl border border-amber-300 bg-amber-50 p-3 text-sm text-amber-900">
                {check}
              </div>
            ))}
          </div>
          <div className="mt-4 rounded-xl border p-3 text-sm text-gray-700">
            kubectl: {data.kubectl.check}
            {data.kubectl.output ? <pre className="mt-2 whitespace-pre-wrap text-xs">{data.kubectl.output}</pre> : null}
          </div>
          <div className="mt-3 text-sm text-[var(--text-muted)]">
            If the checks are green, this rehearsal is telling you the deployment path is likely safe. If they are red or missing, expect
            extra risk during rollout.
          </div>
        </>
      )}
    </section>
  );
}
