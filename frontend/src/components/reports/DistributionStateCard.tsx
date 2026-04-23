import type { ReportDistribution, ReportPolicyDecision } from "../../types/report";

type Props = {
  distribution?: ReportDistribution | null;
  decisions: ReportPolicyDecision[];
};

export default function DistributionStateCard({ distribution, decisions }: Props) {
  return (
    <section className="report-section rounded-2xl border bg-white p-5 shadow-sm">
      <h2 className="mb-4 text-lg font-semibold">Distribution Control</h2>

      <div className="mb-4 text-sm text-gray-600">
        Current state: {distribution?.state ?? "internal_draft"}
      </div>

      <div className="space-y-3">
        {decisions.map((item) => (
          <div key={item.action} className="rounded-xl border p-3">
            <div className="font-medium">{item.action}</div>
            <div className="mt-1 text-sm text-gray-600">
              Allowed: {item.allowed ? "Yes" : "No"}
            </div>
            <div className="mt-1 text-sm text-gray-700">{item.reason}</div>
          </div>
        ))}
      </div>
    </section>
  );
}
