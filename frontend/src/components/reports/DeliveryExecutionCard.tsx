import type { ReportDeliveryExecution } from "../../types/report";

type Props = {
  items: ReportDeliveryExecution[];
};

export default function DeliveryExecutionCard({ items }: Props) {
  return (
    <section className="rounded-2xl border bg-white p-5 shadow-sm">
      <h2 className="mb-4 text-lg font-semibold">Delivery Executions</h2>

      {items.length === 0 ? (
        <div className="text-sm text-gray-500">No delivery executions recorded.</div>
      ) : (
        <div className="space-y-3">
          {items.map((item) => (
            <div key={item.id} className="rounded-xl border p-3">
              <div className="font-medium">
                {item.provider} · {item.execution_state}
              </div>
              <div className="mt-1 text-sm text-gray-600">
                Duration {item.duration_ms ?? 0} ms · {item.executed_at}
              </div>
              <div className="mt-1 text-sm text-gray-700">
                {item.error_message ?? "No execution error"}
              </div>
            </div>
          ))}
        </div>
      )}
    </section>
  );
}
