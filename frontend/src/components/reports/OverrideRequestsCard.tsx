import type { ReportOverride } from "../../types/report";

type Props = {
  items: ReportOverride[];
};

export default function OverrideRequestsCard({ items }: Props) {
  return (
    <section className="report-section rounded-2xl border bg-white p-5 shadow-sm">
      <h2 className="mb-4 text-lg font-semibold">Exception / Override Records</h2>

      {items.length === 0 ? (
        <div className="text-sm text-gray-500">No override requests recorded.</div>
      ) : (
        <div className="space-y-3">
          {items.map((item) => (
            <div key={item.id} className="rounded-xl border p-3">
              <div className="font-medium">{item.requested_action}</div>
              <div className="mt-1 text-sm text-gray-600">
                {item.requested_at} · {item.actor ?? "unknown"} · Approved:{" "}
                {item.approved ? "Yes" : "No"}
              </div>
              <div className="mt-1 text-sm text-gray-700">{item.reason}</div>
            </div>
          ))}
        </div>
      )}
    </section>
  );
}
