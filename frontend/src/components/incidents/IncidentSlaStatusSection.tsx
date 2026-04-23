import type { IncidentSla } from "../../types/incident";

type Props = {
  sla?: IncidentSla | null;
};

export default function IncidentSlaStatusSection({ sla }: Props) {
  return (
    <section className="analytics-surface surface-card p-4">
      <div className="analytics-surface__header">
        <div>
          <div className="analytics-surface__eyebrow">SLA status</div>
          <h3 className="analytics-surface__title">Timing pressure for this incident</h3>
        </div>
      </div>
      {!sla ? (
        <div className="text-sm text-gray-500">No SLA data available.</div>
      ) : (
        <>
          <div className="text-sm font-medium">{sla.status}</div>
          <div className="mt-3 space-y-1 text-sm text-gray-600">
            <div>Opened: {sla.opened_at ?? "N/A"}</div>
            <div>SLA due: {sla.sla_due ?? "N/A"}</div>
            <div>Resolved: {sla.resolved_at ?? "N/A"}</div>
            <div>Closed: {sla.closed_at ?? "N/A"}</div>
          </div>
        </>
      )}
    </section>
  );
}
