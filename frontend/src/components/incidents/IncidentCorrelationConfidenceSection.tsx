import type { IncidentCorrelationConfidence } from "../../types/incident";

type Props = {
  items: IncidentCorrelationConfidence[];
};

export default function IncidentCorrelationConfidenceSection({ items }: Props) {
  return (
    <section className="analytics-surface surface-card p-4">
      <div className="analytics-surface__header">
        <div>
          <div className="analytics-surface__eyebrow">Correlation confidence</div>
          <h3 className="analytics-surface__title">How strongly the links are holding</h3>
        </div>
      </div>

      {items.length === 0 ? (
        <div className="text-sm text-gray-500">No correlation confidence data available.</div>
      ) : (
        <div className="space-y-3">
          {items.map((item) => (
            <div key={item.event_id} className="rounded-xl border border-[var(--border)] bg-white p-3">
              <div className="flex items-center justify-between gap-4">
                <div className="text-sm font-semibold">{item.source ?? "unknown-source"}</div>
                <div className="text-sm">
                  {Math.round(item.score * 100)}% · {item.level}
                </div>
              </div>
              <div className="mt-1 text-sm text-gray-600">{item.event_time ?? "no timestamp"}</div>
              <div className="mt-2 text-sm text-gray-700">{item.message ?? "No message"}</div>
            </div>
          ))}
        </div>
      )}
    </section>
  );
}
