import type { ReportReleaseLog } from "../../types/report";

type Props = {
  items: ReportReleaseLog[];
};

export default function ReleaseHistoryCard({ items }: Props) {
  return (
    <section className="report-section rounded-2xl border bg-white p-5 shadow-sm">
      <h2 className="mb-4 text-lg font-semibold">Release History</h2>

      {items.length === 0 ? (
        <div className="text-sm text-gray-500">No release history recorded.</div>
      ) : (
        <div className="space-y-3">
          {items.map((item) => (
            <div key={item.id} className="rounded-xl border p-3">
              <div className="font-medium">{item.release_state}</div>
              <div className="mt-1 text-sm text-gray-600">
                {item.released_at} · {item.actor ?? "unknown"}
              </div>
              <div className="mt-1 text-sm text-gray-700">
                Channels: {item.channel_codes.join(", ")} · Groups: {item.group_codes.join(", ")}
              </div>
            </div>
          ))}
        </div>
      )}
    </section>
  );
}
