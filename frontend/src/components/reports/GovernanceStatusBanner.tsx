import type { ReportGovernance } from "../../types/report";

type Props = {
  data: ReportGovernance | null;
};

export default function GovernanceStatusBanner({ data }: Props) {
  if (!data) return null;

  return (
    <section className="report-section rounded-2xl border bg-white p-5 shadow-sm">
      <div className="flex flex-wrap items-center gap-4">
        <div>
          <div className="text-sm text-gray-500">Overall quality</div>
          <div className="text-xl font-semibold">{data.overall_quality}</div>
        </div>
        <div>
          <div className="text-sm text-gray-500">Release ready</div>
          <div className="text-xl font-semibold">{data.release_ready ? "Yes" : "No"}</div>
        </div>
        <div>
          <div className="text-sm text-gray-500">Approval required</div>
          <div className="text-xl font-semibold">{data.approval_required ? "Yes" : "No"}</div>
        </div>
        <div>
          <div className="text-sm text-gray-500">Approval state</div>
          <div className="text-xl font-semibold">{data.approval?.state ?? "N/A"}</div>
        </div>
      </div>
    </section>
  );
}
