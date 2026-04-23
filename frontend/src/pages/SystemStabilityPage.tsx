import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { ControlPageFrame, ControlSection, StabilityTrendChart } from "../components/control";
import EmptyState from "../components/shared/EmptyState";
import WorkflowGuide from "../components/shared/WorkflowGuide";
import ObservabilityStatusCard from "../components/charts/ObservabilityStatusCard";
import IncidentPressureChart from "../components/charts/IncidentPressureChart";
import ReportTrendSection from "../components/reports/ReportTrendSection";
import { getAnalyticsSummary, getObservabilityStatus } from "../api/analytics";
import { listIncidents } from "../api/incidents";
import type { AnalyticsSummary, ObservabilityStatus } from "../types/analytics";
import type { IncidentRead } from "../types/incident";

function looksDatabaseRelated(incident: IncidentRead) {
  const text = [
    incident.number,
    incident.category,
    incident.subcategory,
    incident.cmdb_ci,
    incident.business_service,
    incident.service_offering,
    incident.short_description,
    incident.description,
  ]
    .filter(Boolean)
    .join(" ")
    .toLowerCase();

  return ["database", "db", "sql", "postgres", "mysql", "oracle", "mariadb", "replica", "query", "latency"].some((term) =>
    text.includes(term),
  );
}

export default function SystemStabilityPage() {
  const [analytics, setAnalytics] = useState<AnalyticsSummary | null>(null);
  const [observability, setObservability] = useState<ObservabilityStatus | null>(null);
  const [incidents, setIncidents] = useState<IncidentRead[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function load() {
      try {
        setLoading(true);
        const [analyticsData, observabilityData, incidentRows] = await Promise.all([
          getAnalyticsSummary(),
          getObservabilityStatus(),
          listIncidents(25, 0),
        ]);
        setAnalytics(analyticsData);
        setObservability(observabilityData);
        setIncidents(incidentRows);
        setError(null);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Failed to load system stability");
      } finally {
        setLoading(false);
      }
    }

    void load();
  }, []);

  if (loading) return <div className="p-6">Loading system stability...</div>;
  if (error) return <div className="p-6 text-red-600">Failed to load system stability: {error}</div>;
  if (!analytics || !observability) return <div className="p-6">No stability data available.</div>;

  const databaseTickets = incidents.filter(looksDatabaseRelated).slice(0, 8);

  return (
    <ControlPageFrame
      title="System Stability"
      subtitle="Entropy view, classification, and trend."
      stateLabel={observability.chaos >= 2 ? "Critical" : observability.chaos >= 1 ? "Unstable" : "Stable"}
      stateTone={observability.chaos >= 2 ? "critical" : observability.chaos >= 1 ? "warning" : "stable"}
      kpis={[
        { label: "Entropy", value: observability.chaos.toFixed(2) },
        { label: "Volatility", value: observability.volatility.toFixed(2) },
        { label: "Instability", value: observability.instability.toFixed(2) },
        { label: "Trend", value: observability.chaos >= 2 ? "Critical" : observability.chaos >= 1 ? "Unstable" : "Stable" },
      ]}
    >
      <div className="rounded-2xl border border-[var(--border)] bg-[var(--surface-soft)] p-3 text-sm text-[var(--text-muted)]">
        Start with the stability state, then jump into the linked tickets if you want to see which incidents are driving the system risk.
      </div>

      <WorkflowGuide
        title="How to use System Stability"
        intro="Use this page when you want the health of the system before drilling into tickets."
        steps={[
          { title: "Read the stability state", detail: "Check entropy, volatility, and the trend classification first." },
          { title: "Find a related ticket", detail: "Use Database Tickets to jump from a system signal into a concrete incident." },
          { title: "Move into analysis", detail: "Open the ticket in Incident Analysis once you want the full evidence trail." },
        ]}
        links={[
          { label: "Open Incident Analysis", to: "/incident-analysis" },
          { label: "Open Incidents", to: "/incidents" },
          { label: "Open Events", to: "/events" },
        ]}
        footer="This page is most useful when you want to connect broad system health back to the specific tickets behind it."
      />

      <div className="grid grid-cols-1 gap-6 xl:grid-cols-2">
        <ObservabilityStatusCard data={observability} />
        {analytics.pressure_breakdown.length === 0 ? (
          <EmptyState title="No pressure data available" description="There are no incident pressure signals to chart yet." />
        ) : (
          <IncidentPressureChart data={analytics.pressure_breakdown} />
        )}
      </div>

      <ControlSection
        title="Database Tickets"
        subtitle="Jump from stability signals into the tickets that look database-related."
      >
        {databaseTickets.length === 0 ? (
          <EmptyState
            title="No database-linked tickets found"
            description="The current incident sample does not contain obvious database-related tickets."
          />
        ) : (
          <div className="grid grid-cols-1 gap-3 md:grid-cols-2 xl:grid-cols-3">
            {databaseTickets.map((incident) => (
              <article key={incident.sys_id} className="rounded-2xl border border-[var(--border)] bg-white p-4 shadow-sm">
                <div className="text-sm font-semibold text-[var(--text)]">{incident.number}</div>
                <div className="mt-1 text-sm text-[var(--text-muted)]">
                  {incident.short_description ?? "No description"}
                </div>
                <div className="mt-2 text-xs text-[var(--text-soft)]">
                  P{incident.priority ?? "N/A"} · {incident.state ?? "N/A"} · {incident.cmdb_ci ?? "Unknown CI"}
                </div>
                <div className="mt-3 flex flex-wrap gap-2">
                  <Link to={`/incident-analysis?incidentId=${encodeURIComponent(incident.sys_id)}`} className="button-primary">
                    Analyze
                  </Link>
                  <Link to={`/incidents/${encodeURIComponent(incident.sys_id)}`} className="button-secondary">
                    Open ticket
                  </Link>
                </div>
              </article>
            ))}
          </div>
        )}
      </ControlSection>

      <ControlSection title="Stability Summary" subtitle="Key signals that determine if the system is moving toward or away from recovery.">
        <div className="grid grid-cols-1 gap-4 md:grid-cols-4">
          <div className="rounded-xl border p-3">
            <div className="text-sm text-gray-500">Entropy</div>
            <div className="mt-1 text-2xl font-bold">{observability.chaos.toFixed(2)}</div>
          </div>
          <div className="rounded-xl border p-3">
            <div className="text-sm text-gray-500">Volatility</div>
            <div className="mt-1 text-2xl font-bold">{observability.volatility.toFixed(2)}</div>
          </div>
          <div className="rounded-xl border p-3">
            <div className="text-sm text-gray-500">Instability</div>
            <div className="mt-1 text-2xl font-bold">{observability.instability.toFixed(2)}</div>
          </div>
          <div className="rounded-xl border p-3">
            <div className="text-sm text-gray-500">Trend</div>
            <div className="mt-1 text-2xl font-bold">
              {observability.chaos >= 2 ? "Critical" : observability.chaos >= 1 ? "Unstable" : "Stable"}
            </div>
          </div>
        </div>
      </ControlSection>

      {analytics.incidents_last_7_buckets.length === 0 ? (
        <EmptyState title="No stability trend data" description="The recent incident bucket series is empty." />
      ) : (
        <>
          <StabilityTrendChart points={analytics.incidents_last_7_buckets.map((item) => item.incident_count)} />
          <ReportTrendSection data={analytics.incidents_last_7_buckets} />
        </>
      )}
    </ControlPageFrame>
  );
}
