import type { DeploymentReadiness } from "../../types/report";

type Props = {
  data: DeploymentReadiness | null;
};

export default function DeploymentReadinessCard({ data }: Props) {
  return (
    <section className="rounded-2xl border bg-white p-5 shadow-sm">
      <h2 className="mb-4 text-lg font-semibold">Deployment Readiness</h2>

      {!data ? (
        <div className="text-sm text-gray-500">No readiness data available.</div>
      ) : (
        <>
          <div className="mb-3 rounded-xl border bg-[var(--surface-soft)] p-3 text-sm text-[var(--text-muted)]">
            <div className="font-semibold text-[var(--text)]">What this means</div>
            <div className="mt-1">
              {data.release_gate_decision === "ALLOW"
                ? "The platform is considered ready to release, so the current checks are passing well enough to proceed."
                : "The platform is not ready to release, so at least one check is telling you to stop and fix the issue first."}
            </div>
          </div>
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
          <div className="mb-3 text-sm text-[var(--text-muted)]">
            In practice, `ALLOW` means you can move forward with much less risk. Any other result means the release gate wants more evidence
            before you continue.
          </div>
          <div className="space-y-2">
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
