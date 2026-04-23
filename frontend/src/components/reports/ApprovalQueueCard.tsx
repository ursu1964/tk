import type { AutonomyApprovalRequest } from "../../types/report";

type Props = {
  items: AutonomyApprovalRequest[];
  selectedId: string | null;
  onSelect: (id: string) => void;
};

export default function ApprovalQueueCard({ items, selectedId, onSelect }: Props) {
  return (
    <section className="rounded-2xl border bg-white p-5 shadow-sm">
      <h2 className="mb-4 text-lg font-semibold">Approval Queue</h2>

      {items.length === 0 ? (
        <div className="text-sm text-gray-500">No pending approvals.</div>
      ) : (
        <div className="space-y-2">
          {items.map((item) => (
            <button
              key={item.id}
              type="button"
              onClick={() => onSelect(item.id)}
              className={`w-full rounded-xl border p-3 text-left text-sm transition ${
                selectedId === item.id ? "border-gray-900 bg-gray-50" : "hover:bg-gray-50"
              }`}
            >
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div className="font-medium">{item.action}</div>
                <div className="text-gray-500">{item.risk}</div>
              </div>
              <div className="mt-1 text-gray-700">{item.reason}</div>
              <div className="mt-1 text-xs text-gray-500">{item.created_at}</div>
            </button>
          ))}
        </div>
      )}
    </section>
  );
}
