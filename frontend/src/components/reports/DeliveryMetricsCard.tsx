import type { ReportDeliveryMetrics } from "../../types/report";

type Props = {
  data?: ReportDeliveryMetrics | null;
};

export default function DeliveryMetricsCard({ data }: Props) {
  if (!data) {
    return (
      <section className="rounded-2xl border bg-white p-5 shadow-sm">
        <h2 className="mb-4 text-lg font-semibold">Delivery Metrics</h2>
        <div className="text-sm text-gray-500">No delivery metrics available.</div>
      </section>
    );
  }

  return (
    <section className="rounded-2xl border bg-white p-5 shadow-sm">
      <h2 className="mb-4 text-lg font-semibold">Delivery Metrics</h2>

      <div className="grid grid-cols-2 gap-3 md:grid-cols-3">
        <div className="rounded-xl border p-3">
          <div className="text-sm text-gray-500">Queued</div>
          <div className="mt-1 text-xl font-semibold">{data.queued_jobs}</div>
        </div>
        <div className="rounded-xl border p-3">
          <div className="text-sm text-gray-500">Delivered</div>
          <div className="mt-1 text-xl font-semibold">{data.delivered_jobs}</div>
        </div>
        <div className="rounded-xl border p-3">
          <div className="text-sm text-gray-500">Failed</div>
          <div className="mt-1 text-xl font-semibold">{data.failed_jobs}</div>
        </div>
        <div className="rounded-xl border p-3">
          <div className="text-sm text-gray-500">Retryable</div>
          <div className="mt-1 text-xl font-semibold">{data.retryable_jobs}</div>
        </div>
        <div className="rounded-xl border p-3">
          <div className="text-sm text-gray-500">Terminal</div>
          <div className="mt-1 text-xl font-semibold">{data.terminal_failures}</div>
        </div>
        <div className="rounded-xl border p-3">
          <div className="text-sm text-gray-500">Avg duration</div>
          <div className="mt-1 text-xl font-semibold">{data.average_duration_ms} ms</div>
        </div>
      </div>
    </section>
  );
}
