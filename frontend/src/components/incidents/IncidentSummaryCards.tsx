import type { IncidentDetailRead } from "../../types/incident";

type Props = {
  incident: IncidentDetailRead;
};

function formatRiskLabel(value?: string | null) {
  return value ?? "N/A";
}

export default function IncidentSummaryCards({ incident }: Props) {
  const relatedServerCount = incident.related_servers.length;
  const relatedApplicationCount = incident.related_applications.length;
  const relatedEventCount = incident.related_events.length;
  const stateLabel = incident.active ? "Active" : "Resolved";

  return (
    <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-4">
      <div className="rounded-2xl border bg-white p-4 shadow-sm">
        <div className="text-sm text-gray-500">Status</div>
        <div className="mt-2 text-2xl font-bold">{stateLabel}</div>
        <div className="mt-1 text-sm text-gray-600">{incident.state ?? "N/A"}</div>
      </div>

      <div className="rounded-2xl border bg-white p-4 shadow-sm">
        <div className="text-sm text-gray-500">SLA State</div>
        <div className="mt-2 text-2xl font-bold">{incident.sla?.status ?? "N/A"}</div>
        <div className="mt-1 text-sm text-gray-600">
          {incident.sla?.sla_due ? new Date(incident.sla.sla_due).toLocaleString() : "No SLA due"}
        </div>
      </div>

      <div className="rounded-2xl border bg-white p-4 shadow-sm">
        <div className="text-sm text-gray-500">Breach Risk</div>
        <div className="mt-2 text-2xl font-bold">
          {incident.breach_risk ? `${Math.round(incident.breach_risk.score * 100)}%` : "N/A"}
        </div>
        <div className="mt-1 text-sm text-gray-600">
          {formatRiskLabel(incident.breach_risk?.label)}
        </div>
      </div>

      <div className="rounded-2xl border bg-white p-4 shadow-sm">
        <div className="text-sm text-gray-500">Related Objects</div>
        <div className="mt-2 text-2xl font-bold">
          {relatedServerCount + relatedApplicationCount + relatedEventCount}
        </div>
        <div className="mt-1 text-sm text-gray-600">
          {relatedServerCount} servers, {relatedApplicationCount} applications, {relatedEventCount} events
        </div>
      </div>
    </div>
  );
}

