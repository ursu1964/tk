import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import Header from "../components/layout/Header";
import { listIncidents } from "../api/incidents";
import type { IncidentRead } from "../types/incident";

export default function IncidentsPage() {
  const navigate = useNavigate();
  const [incidents, setIncidents] = useState<IncidentRead[]>([]);
  const [offset, setOffset] = useState(0);
  const [hasMore, setHasMore] = useState(true);
  const [loading, setLoading] = useState(true);
  const [loadingMore, setLoadingMore] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const pageSize = 100;
  const priorityBreakdown = incidents.reduce(
    (acc, item) => {
      if (item.priority === 1) acc.p1 += 1;
      else if (item.priority === 2) acc.p2 += 1;
      else acc.lower += 1;
      return acc;
    },
    { p1: 0, p2: 0, lower: 0 },
  );

  useEffect(() => {
    async function load() {
      try {
        setLoading(true);
        const result = await listIncidents(pageSize, 0);
        setIncidents(result);
        setOffset(result.length);
        setHasMore(result.length === pageSize);
        setError(null);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Failed to load incidents");
      } finally {
        setLoading(false);
      }
    }

    void load();
  }, []);

  async function handleLoadMore() {
    try {
      setLoadingMore(true);
      const result = await listIncidents(pageSize, offset);
      setIncidents((current) => [...current, ...result]);
      setOffset((current) => current + result.length);
      setHasMore(result.length === pageSize);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load more incidents");
    } finally {
      setLoadingMore(false);
    }
  }

  if (loading) {
    return <div className="p-6">Loading incidents...</div>;
  }

  if (error) {
    return <div className="p-6 text-red-600">Failed to load incidents: {error}</div>;
  }

  return (
    <div className="space-y-6">
      <Header title="Incidents" subtitle="Source-of-truth incident list for drilldown and topology navigation." />

      <div className="rounded-2xl border border-[var(--border)] bg-[var(--surface-soft)] p-3 text-sm text-[var(--text-muted)]">
        Click a ticket number or the <span className="font-semibold text-[var(--text)]">Analyze</span> badge to start working on a ticket.
        If you want the full record first, use <span className="font-semibold text-[var(--text)]">Open ticket</span>.
      </div>

      <section className="rounded-2xl border bg-white p-5 shadow-sm">
        <div className="mb-4 rounded-2xl border bg-[var(--surface-soft)] p-4 text-sm text-[var(--text-muted)]">
          <div className="font-semibold text-[var(--text)]">Quick risk summary</div>
          <div className="mt-1">
            {priorityBreakdown.p1} P1 · {priorityBreakdown.p2} P2 · {priorityBreakdown.lower} lower priority
          </div>
          <div className="mt-1">
            In practice, a higher P1/P2 count means the queue has more urgent work, so you should start with the highest-priority tickets
            first.
          </div>
        </div>
        <div className="space-y-2">
          {incidents.length === 0 ? (
            <div className="text-sm text-gray-500">No incidents available.</div>
          ) : (
            incidents.map((incident) => (
              <article
                key={incident.sys_id}
                className="w-full rounded-xl border p-4 text-left transition hover:bg-gray-50"
              >
                <div className="flex flex-wrap items-center justify-between gap-3">
                  <div>
                    <div className="flex flex-wrap items-center gap-2">
                      <Link
                        to={`/incident-analysis?incidentId=${incident.sys_id}`}
                        className="font-medium text-[var(--text)] underline-offset-4 hover:text-[var(--primary-strong)] hover:underline"
                      >
                        <span className="sr-only">Analyze </span>
                        {incident.number}
                      </Link>
                      <Link
                        to={`/incident-analysis?incidentId=${incident.sys_id}`}
                        className="rounded-full border border-[var(--border)] bg-[var(--surface-soft)] px-2.5 py-0.5 text-[10px] font-semibold uppercase tracking-wide text-[var(--primary-strong)] transition hover:border-[var(--primary)] hover:text-[var(--primary)]"
                      >
                        Analyze
                      </Link>
                    </div>
                    <div className="mt-1 text-sm text-gray-600">
                      {incident.short_description ?? "No description"}
                    </div>
                  </div>
                  <div className="text-sm text-gray-500">
                    {incident.priority ? `P${incident.priority}` : "P?"} · {incident.state ?? "unknown"}
                  </div>
                </div>
                <div className="mt-3 flex flex-wrap gap-2">
                  <button
                    type="button"
                    onClick={(event) => {
                      event.stopPropagation();
                      navigate(`/incident-analysis?incidentId=${incident.sys_id}`);
                    }}
                    className="rounded-lg border border-[var(--border)] bg-[var(--surface-soft)] px-3 py-1 text-xs font-medium text-[var(--text)] transition hover:border-[var(--primary)] hover:text-[var(--primary-strong)]"
                  >
                    Open in Incident Analysis
                  </button>
                  <button
                    type="button"
                    onClick={(event) => {
                      event.stopPropagation();
                      navigate(`/incidents/${incident.sys_id}`);
                    }}
                    className="rounded-lg border border-[var(--border)] bg-white px-3 py-1 text-xs font-medium text-[var(--text)] transition hover:border-[var(--primary)] hover:text-[var(--primary-strong)]"
                  >
                    Open ticket
                  </button>
                </div>
              </article>
            ))
          )}
        </div>

        <div className="mt-4 flex items-center justify-between gap-3">
          <div className="text-sm text-gray-500">{incidents.length} incidents loaded</div>
          <button
            type="button"
            onClick={handleLoadMore}
            disabled={!hasMore || loadingMore}
            className="rounded-xl border px-4 py-2 text-sm font-medium disabled:opacity-50"
          >
            {loadingMore ? "Loading..." : hasMore ? "Load More" : "No More"}
          </button>
        </div>
      </section>
    </div>
  );
}
