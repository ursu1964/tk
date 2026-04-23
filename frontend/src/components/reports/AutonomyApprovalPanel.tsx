import type { AutonomyApprovalRequest } from "../../types/report";

type Props = {
  items: AutonomyApprovalRequest[];
  selectedId: string | null;
  onSelect: (id: string) => void;
  onApprove: () => void;
  onReject: () => void;
};

export default function AutonomyApprovalPanel({ items, selectedId, onSelect, onApprove, onReject }: Props) {
  return (
    <section className="rounded-2xl border bg-white p-5 shadow-sm">
      <h2 className="mb-4 text-lg font-semibold">Approval Panel</h2>
      <div className="mb-4 rounded-xl border bg-[var(--surface-soft)] p-3 text-sm text-[var(--text-muted)]">
        <div className="font-semibold text-[var(--text)]">What this means</div>
        <div className="mt-1">
          This is where you review pending autonomous actions. Select the request, read why it was proposed, then approve or reject it.
        </div>
      </div>

      {items.length === 0 ? (
        <div className="text-sm text-gray-500">No pending approvals.</div>
      ) : (
        <div className="space-y-3">
          {items.map((item) => (
            <button
              key={item.id}
              type="button"
              onClick={() => onSelect(item.id)}
              className={`w-full rounded-xl border p-3 text-left transition ${
                selectedId === item.id ? "border-gray-900 bg-gray-50" : "hover:bg-gray-50"
              }`}
            >
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div className="font-medium">{item.action}</div>
                <div className="text-sm text-gray-500">{item.risk} risk</div>
              </div>
              <div className="mt-1 text-sm text-gray-700">{item.reason}</div>
              <div className="mt-1 text-xs text-gray-500">{item.created_at}</div>
            </button>
          ))}
        </div>
      )}

      <div className="mt-4 flex flex-wrap gap-3">
        <button
          type="button"
          className="rounded-xl border px-4 py-2 text-sm font-medium disabled:opacity-50"
          onClick={onApprove}
          disabled={!selectedId}
        >
          Approve
        </button>
        <button
          type="button"
          className="rounded-xl border px-4 py-2 text-sm font-medium disabled:opacity-50"
          onClick={onReject}
          disabled={!selectedId}
        >
          Reject
        </button>
      </div>
    </section>
  );
}
