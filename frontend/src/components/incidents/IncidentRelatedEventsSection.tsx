import type { IncidentRelatedEvent } from "../../types/incident";
import Panel from "../shared/Panel";
import { Link } from "react-router-dom";

type Props = {
  events: IncidentRelatedEvent[];
};

export default function IncidentRelatedEventsSection({ events }: Props) {
  return (
    <Panel
      title="Related Events"
      subtitle="Event rows linked to this incident and the broader stream."
      action={
        <Link to="/events" className="button-secondary">
          Open Events
        </Link>
      }
    >
      {events.length === 0 ? (
        <div className="text-sm text-[var(--text-muted)]">No related events found.</div>
      ) : (
        <div className="space-y-3">
          {events.map((event) => (
            <div key={event.id} className="rounded-2xl border border-[var(--border)] bg-[var(--surface-soft)] p-3">
              <div className="text-sm font-semibold text-[var(--text)]">
                {event.source ?? "unknown-source"} · {event.severity ?? "unknown"}
              </div>
              <div className="mt-1 text-sm text-[var(--text-muted)]">
                {event.event_time ? new Date(event.event_time).toLocaleString() : "no timestamp"}
              </div>
              <div className="mt-2 text-sm text-[var(--text-soft)]">{event.message ?? "No message"}</div>
            </div>
          ))}
        </div>
      )}
    </Panel>
  );
}
