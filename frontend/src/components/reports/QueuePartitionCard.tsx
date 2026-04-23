import type { QueuePartition } from "../../types/report";

type Props = {
  items: QueuePartition[];
};

export default function QueuePartitionCard({ items }: Props) {
  return (
    <section className="rounded-2xl border bg-white p-5 shadow-sm">
      <h2 className="mb-4 text-lg font-semibold">Queue Partitions</h2>
      {items.length === 0 ? (
        <div className="text-sm text-gray-500">No queue partition data.</div>
      ) : (
        <div className="space-y-3">
          {items.map((item) => (
            <div key={`${item.partition_key}-${item.environment}`} className="rounded-xl border p-3">
              <div className="font-medium">{item.partition_key}</div>
              <div className="mt-1 text-sm text-gray-600">
                Environment {item.environment} · Queued {item.queued_jobs} · Retryable {item.retryable_jobs}
              </div>
            </div>
          ))}
        </div>
      )}
    </section>
  );
}
