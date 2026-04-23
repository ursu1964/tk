import type { ReportControlPlane } from "../../types/report";

type Props = {
  data: ReportControlPlane | null;
};

export default function PolicyStatusBanner({ data }: Props) {
  if (!data) {
    return null;
  }

  const releaseDecision = data.policy_decisions.find((item) => item.action === "release");

  return (
    <section className="report-section rounded-2xl border bg-white p-5 shadow-sm">
      <div className="flex flex-wrap items-center gap-6">
        <div>
          <div className="text-sm text-gray-500">Role</div>
          <div className="text-xl font-semibold">{data.role}</div>
        </div>
        <div>
          <div className="text-sm text-gray-500">Distribution state</div>
          <div className="text-xl font-semibold">{data.distribution?.state ?? "internal_draft"}</div>
        </div>
        <div>
          <div className="text-sm text-gray-500">Release allowed</div>
          <div className="text-xl font-semibold">{releaseDecision?.allowed ? "Yes" : "No"}</div>
        </div>
      </div>
    </section>
  );
}
