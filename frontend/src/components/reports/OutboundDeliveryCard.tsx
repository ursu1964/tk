import type { ReportOutboundJob } from "../../types/report";

type Props = {
  items: ReportOutboundJob[];
};

export default function OutboundDeliveryCard({ items }: Props) {
  return (
    <section className="report-section rounded-2xl border bg-white p-5 shadow-sm">
      <h2 className="mb-4 text-lg font-semibold">Outbound Delivery Jobs</h2>

      {items.length === 0 ? (
        <div className="text-sm text-gray-500">No outbound jobs recorded.</div>
      ) : (
        <div className="space-y-3">
          {items.map((item) => (
            <div key={item.id} className="rounded-xl border p-3">
              <div className="font-medium">
                {item.channel_code} · {item.group_code ?? "no-group"}
              </div>
              <div className="mt-1 text-sm text-gray-600">
                State {item.state} · Retries {item.retry_count}/{item.max_retries}
              </div>
              <div className="mt-1 text-sm text-gray-700">
                {item.last_error ?? "No delivery error"}
              </div>
            </div>
          ))}
        </div>
      )}
    </section>
  );
}
