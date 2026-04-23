import type { DeadLetterRecord } from "../../types/report";

type Props = {
  items: DeadLetterRecord[];
};

export default function DeadLetterQueueCard({ items }: Props) {
  return (
    <section className="rounded-2xl border bg-white p-5 shadow-sm">
      <h2 className="mb-4 text-lg font-semibold">Dead-Letter Queue</h2>

      {items.length === 0 ? (
        <div className="text-sm text-gray-500">No dead-letter records.</div>
      ) : (
        <div className="space-y-3">
          {items.map((item) => (
            <div key={item.id} className="rounded-xl border p-3">
              <div className="font-medium">
                {item.channel_code} · {item.reason_code}
              </div>
              <div className="mt-1 text-sm text-gray-600">{item.created_at}</div>
              <div className="mt-1 text-sm text-gray-700">{item.error_message ?? "No error message"}</div>
            </div>
          ))}
        </div>
      )}
    </section>
  );
}
