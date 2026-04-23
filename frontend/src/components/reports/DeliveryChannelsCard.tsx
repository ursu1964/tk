import type { ReportChannel } from "../../types/report";

type Props = {
  items: ReportChannel[];
};

export default function DeliveryChannelsCard({ items }: Props) {
  return (
    <section className="report-section rounded-2xl border bg-white p-5 shadow-sm">
      <h2 className="mb-4 text-lg font-semibold">Release Channels</h2>

      <div className="space-y-3">
        {items.length === 0 ? (
          <div className="text-sm text-gray-500">No channels configured.</div>
        ) : (
          items.map((item) => (
            <div key={item.channel_code} className="rounded-xl border p-3">
              <div className="font-medium">{item.display_name}</div>
              <div className="mt-1 text-sm text-gray-600">
                {item.channel_code} · Enabled: {item.enabled ? "Yes" : "No"}
              </div>
            </div>
          ))
        )}
      </div>
    </section>
  );
}
