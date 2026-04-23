import type { ReportAuditEvent } from "../../types/report";

type Props = {
  items: ReportAuditEvent[];
};

export default function ReportAuditTrailCard({ items }: Props) {
  return (
    <section className="report-section rounded-2xl border bg-white p-5 shadow-sm">
      <h2 className="mb-4 text-lg font-semibold">Audit Trail</h2>

      {items.length === 0 ? (
        <div className="text-sm text-gray-500">No audit events recorded.</div>
      ) : (
        <div className="space-y-3">
          {items.map((item) => (
            <div key={item.id} className="rounded-xl border p-3">
              <div className="font-medium">{item.event_type}</div>
              <div className="mt-1 text-sm text-gray-600">
                {new Date(item.event_at).toLocaleString()} · {item.actor ?? "system"}
              </div>
              <div className="mt-1 text-sm text-gray-700">{item.note ?? "No note"}</div>
            </div>
          ))}
        </div>
      )}
    </section>
  );
}
