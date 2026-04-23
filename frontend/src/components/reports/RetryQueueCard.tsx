import type { ReportOutboundJob } from "../../types/report";

type Props = {
  items: ReportOutboundJob[];
  onSend: (jobId: string, recipients: string[]) => void;
};

export default function RetryQueueCard({ items, onSend }: Props) {
  const retryable = items.filter((item) => item.state === "failed_retryable" || item.state === "queued");

  return (
    <section className="report-section rounded-2xl border bg-white p-5 shadow-sm">
      <h2 className="mb-4 text-lg font-semibold">Retry / Queue Control</h2>

      {retryable.length === 0 ? (
        <div className="text-sm text-gray-500">No queued or retryable outbound jobs.</div>
      ) : (
        <div className="space-y-3">
          {retryable.map((item) => (
            <div key={item.id} className="rounded-xl border p-3">
              <div className="flex items-start justify-between gap-3">
                <div>
                  <div className="font-medium">{item.channel_code}</div>
                  <div className="mt-1 text-sm text-gray-600">
                    {item.state} · Next retry {item.next_retry_at ?? "not scheduled"}
                  </div>
                </div>
                <button
                  type="button"
                  className="rounded-lg border px-3 py-1 text-sm font-medium hover:bg-gray-50"
                  onClick={() => onSend(item.id, item.group_code ? [`${item.group_code}@local`] : [])}
                >
                  Send
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </section>
  );
}
