import type { NotificationTemplate } from "../../types/report";

type Props = {
  items: NotificationTemplate[];
};

export default function NotificationTemplatesCard({ items }: Props) {
  return (
    <section className="report-section rounded-2xl border bg-white p-5 shadow-sm">
      <h2 className="mb-4 text-lg font-semibold">Notification Templates</h2>

      <div className="space-y-3">
        {items.length === 0 ? (
          <div className="text-sm text-gray-500">No notification templates available.</div>
        ) : (
          items.map((item) => (
            <div key={item.template_code} className="rounded-xl border p-3">
              <div className="font-medium">{item.template_code}</div>
              <div className="mt-1 text-sm text-gray-600">
                Channel {item.channel_code} · Enabled: {item.enabled ? "Yes" : "No"}
              </div>
            </div>
          ))
        )}
      </div>
    </section>
  );
}
