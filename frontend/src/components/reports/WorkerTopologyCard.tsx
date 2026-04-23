import type { WorkerTopology } from "../../types/report";

type Props = {
  data: WorkerTopology | null;
};

export default function WorkerTopologyCard({ data }: Props) {
  if (!data) {
    return (
      <section className="rounded-2xl border bg-white p-5 shadow-sm">
        <h2 className="mb-4 text-lg font-semibold">Worker Topology</h2>
        <div className="text-sm text-gray-500">No worker topology available.</div>
      </section>
    );
  }

  return (
    <section className="rounded-2xl border bg-white p-5 shadow-sm">
      <h2 className="mb-4 text-lg font-semibold">Worker Topology</h2>
      <div className="grid grid-cols-2 gap-3">
        <div className="rounded-xl border p-3">Environment: {data.environment}</div>
        <div className="rounded-xl border p-3">Partition: {data.worker_partition}</div>
        <div className="rounded-xl border p-3">Workers: {data.worker_partitions}</div>
        <div className="rounded-xl border p-3">Worker ID: {data.worker_id}</div>
      </div>
    </section>
  );
}
