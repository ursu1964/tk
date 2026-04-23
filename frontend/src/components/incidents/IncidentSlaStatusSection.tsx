import type { IncidentSla } from "../../types/incident";

type Props = {
  sla?: IncidentSla | null;
};

export default function IncidentSlaStatusSection({ sla }: Props) {
  return (
    <section className="rounded-2xl border bg-white p-4 shadow-sm">
      <h2 className="mb-3 text-lg font-semibold">SLA Status</h2>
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

