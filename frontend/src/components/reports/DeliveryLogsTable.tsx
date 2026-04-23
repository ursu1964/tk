import type { ReportDeliveryLog } from "../../types/report";

type Props = {
  items: ReportDeliveryLog[];
};

export default function DeliveryLogsTable({ items }: Props) {
  return (
    <section className="report-section rounded-2xl border bg-white p-5 shadow-sm">
      <h2 className="mb-4 text-lg font-semibold">Delivery Logs</h2>

      {items.length === 0 ? (
        <div className="text-sm text-gray-500">No delivery logs recorded.</div>
      ) : (
        <div className="space-y-3">
          {items.map((item) => (
            <div key={item.id} className="rounded-xl border p-3">
              <div className="font-medium">
                {item.channel_code} → {item.group_code}
              </div>
              <div className="mt-1 text-sm text-gray-600">
                State: {item.delivery_state} · Attempted: {item.attempted_at}
              </div>
              <div className="mt-1 text-sm text-gray-700">{item.note ?? "No note"}</div>
            </div>
          ))}
        </div>
      )}
    </section>
  );
}
