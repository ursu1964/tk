import type { ReportPublishRecord } from "../../types/report";

type Props = {
  items: ReportPublishRecord[];
};

export default function PortalPublishCard({ items }: Props) {
  return (
    <section className="report-section rounded-2xl border bg-white p-5 shadow-sm">
      <h2 className="mb-4 text-lg font-semibold">Portal Publishing</h2>

      {items.length === 0 ? (
        <div className="text-sm text-gray-500">No portal publish records.</div>
      ) : (
        <div className="space-y-3">
          {items.map((item) => (
            <div key={item.id} className="rounded-xl border p-3">
              <div className="font-medium">{item.publish_target}</div>
              <div className="mt-1 text-sm text-blue-600">{item.publish_url}</div>
              <div className="mt-1 text-sm text-gray-600">
                {item.published_at} · {item.published_by ?? "system"}
              </div>
            </div>
          ))}
        </div>
      )}
    </section>
  );
}
