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
      <div className="analytics-stat-card">
        <div className="analytics-stat-card__label">Status</div>
        <div className="analytics-stat-card__value">{stateLabel}</div>
        <div className="analytics-stat-card__detail">{incident.state ?? "N/A"}</div>
      </div>

      <div className="analytics-stat-card">
        <div className="analytics-stat-card__label">SLA State</div>
        <div className="analytics-stat-card__value">{incident.sla?.status ?? "N/A"}</div>
        <div className="analytics-stat-card__detail">
          {incident.sla?.sla_due ? new Date(incident.sla.sla_due).toLocaleString() : "No SLA due"}
        </div>
      </div>

      <div className="analytics-stat-card">
        <div className="analytics-stat-card__label">Breach Risk</div>
        <div className="analytics-stat-card__value">
          {incident.breach_risk ? `${Math.round(incident.breach_risk.score * 100)}%` : "N/A"}
        </div>
        <div className="analytics-stat-card__detail">{formatRiskLabel(incident.breach_risk?.label)}</div>
      </div>

      <div className="analytics-stat-card">
        <div className="analytics-stat-card__label">Related Objects</div>
        <div className="analytics-stat-card__value">{relatedServerCount + relatedApplicationCount + relatedEventCount}</div>
        <div className="analytics-stat-card__detail">
          {relatedServerCount} servers, {relatedApplicationCount} applications, {relatedEventCount} events
        </div>
      </div>
    </div>
  );
}
