type Props = {
  selectedJobId: string | null;
  onReplay: () => void;
  onCancel: () => void;
  onResetRetry: () => void;
};

export default function RecoveryControlsCard({ selectedJobId, onReplay, onCancel, onResetRetry }: Props) {
  return (
    <section className="rounded-2xl border bg-white p-5 shadow-sm">
      <h2 className="mb-4 text-lg font-semibold">Admin Recovery Controls</h2>
      <div className="mb-3 text-sm text-gray-600">
        Selected job: {selectedJobId ?? "none"}
      </div>
      <div className="flex flex-wrap gap-3">
        <button className="rounded-xl border px-4 py-2 disabled:opacity-50" onClick={onReplay} disabled={!selectedJobId}>
          Replay
        </button>
        <button className="rounded-xl border px-4 py-2 disabled:opacity-50" onClick={onCancel} disabled={!selectedJobId}>
          Cancel
        </button>
        <button className="rounded-xl border px-4 py-2 disabled:opacity-50" onClick={onResetRetry} disabled={!selectedJobId}>
          Reset Retry
        </button>
      </div>
    </section>
  );
}
