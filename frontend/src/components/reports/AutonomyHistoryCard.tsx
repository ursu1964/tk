import type { AutonomyHistory } from "../../types/report";

type Props = {
  data: AutonomyHistory | null;
};

export default function AutonomyHistoryCard({ data }: Props) {
  return (
    <section className="rounded-2xl border bg-white p-5 shadow-sm">
      <h2 className="mb-4 text-lg font-semibold">Autonomy History</h2>
      <div className="mb-4 rounded-xl border bg-[var(--surface-soft)] p-3 text-sm text-[var(--text-muted)]">
        <div className="font-semibold text-[var(--text)]">What this means</div>
        <div className="mt-1">
          This is the record of what the autonomy layer asked for and what it actually did. Use it when you need to explain a decision
          after the fact.
        </div>
      </div>

      {!data ? (
        <div className="text-sm text-gray-500">No autonomy history loaded.</div>
      ) : (
        <div className="space-y-4">
          <div>
            <div className="mb-2 text-sm font-medium text-gray-600">Approval Requests</div>
            <div className="space-y-2">
              {data.approvals.map((item) => (
                <div key={item.id} className="rounded-xl border p-3 text-sm">
                  <div className="font-medium">
                    {item.action} · {item.status}
                  </div>
                  <div className="mt-1 text-gray-600">{item.reason}</div>
                </div>
              ))}
            </div>
          </div>

          <div>
            <div className="mb-2 text-sm font-medium text-gray-600">Executed Actions</div>
            <div className="space-y-2">
              {data.events.map((item) => (
                <div key={item.id} className="rounded-xl border p-3 text-sm">
                  <div className="font-medium">
                    {item.action} · {item.result_state}
                  </div>
                  <div className="mt-1 text-gray-600">{item.created_at}</div>
                  <div className="mt-1 text-gray-700">{item.note ?? "No note"}</div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </section>
  );
}
