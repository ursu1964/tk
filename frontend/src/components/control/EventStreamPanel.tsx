type EventItem = {
  event_type: string;
  timestamp: string;
  status?: string;
};

type Props = {
  events: EventItem[];
};

export default function EventStreamPanel({ events }: Props) {
  return (
    <div className="event-stream">
      {events.length === 0 ? (
        <div style={{ padding: "0.9rem", color: "var(--text-muted)", fontSize: "0.9rem" }}>No live events yet.</div>
      ) : (
        events.map((event, index) => (
          <div key={`${event.event_type}-${event.timestamp}-${index}`} className="event-stream__item">
            <span className="event-stream__type">{event.event_type}</span>
            <span className="event-stream__timestamp">{event.timestamp}</span>
            {event.status ? <span className="event-stream__status">{event.status}</span> : null}
          </div>
        ))
      )}
    </div>
  );
}
