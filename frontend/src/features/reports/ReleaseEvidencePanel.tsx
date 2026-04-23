import type { ReleaseReportArtifact } from "../../types/releaseReport";
import type { ReleaseReportValidation } from "../../types/releaseReport";
import Panel from "../../components/shared/Panel";
import StatusPill from "../../components/shared/StatusPill";
import EmptyState from "../../components/shared/EmptyState";

type Props = {
  validation: ReleaseReportValidation;
  artifact?: ReleaseReportArtifact | null;
};

export default function ReleaseEvidencePanel({ validation, artifact }: Props) {
  return (
    <Panel
      title="Release Evidence"
      subtitle="Evidence completeness, verdict correctness, and missing artifact detection."
      action={<StatusPill label={validation.complete ? "complete" : "incomplete"} tone={validation.complete ? "stable" : "critical"} />}
    >
      <div className="grid grid-cols-1 gap-3 md:grid-cols-3">
        <div className="rounded-xl border p-3 text-sm">
          <div className="text-gray-500">Verdict</div>
          <div className="mt-1 font-semibold">{validation.verdict_ok ? "valid" : "invalid"}</div>
        </div>
        <div className="rounded-xl border p-3 text-sm">
          <div className="text-gray-500">Missing</div>
          <div className="mt-1 font-semibold">{validation.missing.length}</div>
        </div>
        <div className="rounded-xl border p-3 text-sm">
          <div className="text-gray-500">Warnings</div>
          <div className="mt-1 font-semibold">{validation.warnings.length}</div>
        </div>
      </div>

      <div className="mt-4 space-y-2">
        {validation.missing.length ? (
          validation.missing.map((item) => (
            <div key={item} className="rounded-xl border border-red-200 bg-red-50 p-3 text-sm text-red-800">
              Missing artifact: {item}
            </div>
          ))
        ) : (
          <EmptyState title="All required evidence present" />
        )}
      </div>

      {validation.warnings.length ? (
        <div className="mt-4 space-y-2">
          {validation.warnings.map((item) => (
            <div key={item} className="rounded-xl border border-amber-200 bg-amber-50 p-3 text-sm text-amber-900">
              {item}
            </div>
          ))}
        </div>
      ) : null}

      {artifact ? (
        <pre className="mt-4 overflow-auto rounded-xl bg-slate-50 p-3 text-xs">{JSON.stringify(artifact, null, 2)}</pre>
      ) : null}
    </Panel>
  );
}
