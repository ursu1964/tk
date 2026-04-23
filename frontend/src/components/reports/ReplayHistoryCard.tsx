import type { AutonomyActionEvent } from "../../types/report";

type Props = {
  items: AutonomyActionEvent[];
};

export default function ReplayHistoryCard({ items }: Props) {
  return (
    <section className="rounded-2xl border bg-white p-5 shadow-sm">
      <h2 className="mb-4 text-lg font-semibold">Replay History</h2>

      {items.length === 0 ? (
        <div className="text-sm text-gray-500">No replay history available.</div>
      ) : (
        <div className="space-y-2">
          {items.slice(0, 8).map((item) => (
            <div key={item.id} className="rounded-xl border p-3 text-sm">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div className="font-medium">{item.action}</div>
                <div className="text-gray-500">{item.result_state}</div>
              </div>
              <div className="mt-1 text-gray-600">{item.note ?? "No note"}</div>
              <div className="mt-1 text-xs text-gray-500">{item.created_at}</div>
            </div>
          ))}
        </div>
      )}
    </section>
  );
}
