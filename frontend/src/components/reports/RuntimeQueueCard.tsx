import type { AnalyticsJobStatus } from "../../types/report";

type Props = {
  jobId: string | null;
  status: AnalyticsJobStatus | null;
  onEnqueue: () => void;
  onRefresh: () => void;
};

export default function RuntimeQueueCard({ jobId, status, onEnqueue, onRefresh }: Props) {
  return (
    <section className="rounded-2xl border bg-white p-5 shadow-sm">
      <h2 className="mb-4 text-lg font-semibold">Runtime Queue</h2>
      <div className="flex flex-wrap gap-3">
        <button className="rounded-xl border px-4 py-2" onClick={onEnqueue}>
          Enqueue Analytics Job
        </button>
        <button className="rounded-xl border px-4 py-2" onClick={onRefresh} disabled={!jobId}>
          Refresh Status
        </button>
      </div>
      <div className="mt-4 text-sm text-gray-600">Job: {jobId ?? "none"}</div>
      <div className="mt-2 rounded-xl border p-3 text-sm text-gray-700">
        Status: {status?.status ?? "unknown"}
      </div>
    </section>
  );
}
