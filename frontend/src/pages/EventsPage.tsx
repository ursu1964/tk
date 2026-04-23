import { useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";
import { ControlPageFrame, ControlSection } from "../components/control";
import PageStateFrame from "../components/shared/PageStateFrame";
import Panel from "../components/shared/Panel";
import StatusPill from "../components/shared/StatusPill";
import { getEventCatalog, getEventStream, type EventStreamItem } from "../api/events";

function formatAnchorLabel(key: string, value: unknown) {
  if (value == null || value === "") return null;
  if (key === "incident_id") return `Incident ${String(value)}`;
  if (key === "analysis_id" || key === "job_id") return `Run ${String(value)}`;
  if (key === "correlation_id") return `Correlation ${String(value)}`;
  return `${key} ${String(value)}`;
}

function anchorHref(key: string, value: unknown) {
  if (value == null || value === "") return null;
  const id = String(value);
  if (key === "incident_id") return `/incidents/${encodeURIComponent(id)}`;
  if (key === "analysis_id" || key === "job_id") return `/predictive-runs/${encodeURIComponent(id)}`;
  return null;
}

function toneForStatus(status: string) {
  if (status === "failed") return "critical";
  if (status === "completed" || status === "success") return "stable";
  if (status === "warning") return "warning";
  return "neutral";
}

export default function EventsPage() {
  const [catalog, setCatalog] = useState<Record<string, string[]>>({});
  const [events, setEvents] = useState<EventStreamItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function load() {
      try {
        setLoading(true);
        const [catalogData, streamData] = await Promise.all([getEventCatalog("core"), getEventStream(40)]);
        setCatalog(catalogData);
        setEvents(streamData);
        setError(null);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Failed to load events");
      } finally {
        setLoading(false);
      }
    }

    void load();
  }, []);

  const categoryEntries = useMemo(() => Object.entries(catalog), [catalog]);
  const totalTypes = useMemo(() => categoryEntries.reduce((total, [, values]) => total + values.length, 0), [categoryEntries]);
  const failedEvents = useMemo(() => events.filter((event) => event.status === "failed").length, [events]);
  const incidentLinkedEvents = useMemo(
    () => events.filter((event) => Boolean(event.anchors?.incident_id)).length,
    [events],
  );

  if (loading) {
    return <PageStateFrame title="Events" description="Loading catalog and event lineage..." tone="neutral" />;
  }

  if (error) {
    return (
      <PageStateFrame
        title="Events"
        description={`Failed to load events: ${error}`}
        tone="critical"
        action={
          <Link to="/audit-replay" className="button-secondary">
            Open Audit & Replay
          </Link>
        }
      />
    );
  }

  return (
    <ControlPageFrame
      title="Events"
      subtitle="Live stream, catalog, and linked incident traces."
      stateLabel="Streamed"
      stateTone="stable"
      kpis={[
        { label: "Event types", value: totalTypes },
        { label: "Recent events", value: events.length },
        { label: "Linked incidents", value: incidentLinkedEvents },
        { label: "Failures", value: failedEvents },
      ]}
    >
      <Panel
        title="Quick Links"
        subtitle="Jump to adjacent views that use the same event backbone."
        className="space-y-4"
      >
        <div className="flex flex-wrap gap-3">
          <Link to="/audit-replay" className="button-primary">
            Open Audit & Replay
          </Link>
          <Link to="/incident-analysis" className="button-secondary">
            Open Incident Analysis
          </Link>
          <Link to="/action-center" className="button-secondary">
            Open Action Center
          </Link>
        </div>
      </Panel>

      <div className="grid grid-cols-1 gap-6 xl:grid-cols-2">
        <Panel title="Event Catalog" subtitle="Production core event families exposed by the backend." className="space-y-4">
          {categoryEntries.length === 0 ? (
            <div className="text-sm text-[var(--text-muted)]">No event catalog available.</div>
          ) : (
            <div className="space-y-4">
              {categoryEntries.map(([category, values]) => (
                <div key={category} className="rounded-2xl border border-[var(--border)] bg-[var(--background)] p-4">
                  <div className="text-sm font-semibold text-[var(--text)]">{category}</div>
                  <div className="mt-2 flex flex-wrap gap-2">
                    {values.length === 0 ? (
                      <span className="text-sm text-[var(--text-muted)]">No entries</span>
                    ) : (
                      values.map((value) => (
                        <span
                          key={`${category}-${value}`}
                          className="rounded-full border border-[var(--border)] bg-white px-3 py-1 text-xs text-[var(--text-soft)]"
                        >
                          {value}
                        </span>
                      ))
                    )}
                  </div>
                </div>
              ))}
            </div>
          )}
        </Panel>

        <Panel title="Stream Snapshot" subtitle="Most recent operational events with safe navigation links." className="space-y-4">
          {events.length === 0 ? (
            <div className="text-sm text-[var(--text-muted)]">No events yet.</div>
          ) : (
            <div className="space-y-3">
              {events.map((event) => {
                const anchors = Object.entries(event.anchors ?? {}).filter(([, value]) => value != null && value !== "");
                return (
                  <article key={event.id} className="rounded-2xl border border-[var(--border)] bg-white p-4 shadow-sm">
                    <div className="flex flex-wrap items-start justify-between gap-3">
                      <div>
                        <div className="text-sm font-semibold text-[var(--text)]">{event.event_type}</div>
                        <div className="mt-1 text-xs text-[var(--text-muted)]">
                          {new Date(event.timestamp).toLocaleString()} · {event.environment}
                        </div>
                      </div>
                      <StatusPill label={event.status} tone={toneForStatus(event.status)} />
                    </div>

                    {anchors.length > 0 ? (
                      <div className="mt-3 flex flex-wrap gap-2">
                        {anchors.map(([key, value]) => {
                          const label = formatAnchorLabel(key, value);
                          if (!label) return null;
                          const href = anchorHref(key, value);
                          const pill = (
                            <span className="rounded-full border border-[var(--border)] bg-[var(--background)] px-3 py-1 text-xs text-[var(--text-soft)]">
                              {label}
                            </span>
                          );
                          return href ? (
                            <Link key={`${event.id}-${key}`} to={href} className="hover:opacity-90">
                              {pill}
                            </Link>
                          ) : (
                            <span key={`${event.id}-${key}`}>{pill}</span>
                          );
                        })}
                      </div>
                    ) : null}
                  </article>
                );
              })}
            </div>
          )}
        </Panel>
      </div>
    </ControlPageFrame>
  );
}
