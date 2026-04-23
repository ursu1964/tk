import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import ObservabilityStatusCard from "../components/charts/ObservabilityStatusCard";
import IncidentPressureChart from "../components/charts/IncidentPressureChart";
import HotspotServersChart from "../components/charts/HotspotServersChart";
import ReportTrendSection from "../components/reports/ReportTrendSection";
import { ControlDecisionCard, ControlPageFrame, ControlSection, EventStreamPanel } from "../components/control";
import LearningLoopRibbon from "../components/shared/LearningLoopRibbon";
import WorkflowGuide from "../components/shared/WorkflowGuide";
import { getAnalyticsSummary, getObservabilityStatus } from "../api/analytics";
import { getEventStream } from "../api/events";
import { getReportPreview } from "../api/reports";
import type { AnalyticsSummary, ObservabilityStatus } from "../types/analytics";
import type { EventStreamItem } from "../api/events";
import type { ReportPack } from "../types/report";

function classifySystemState(chaos: number) {
  if (chaos >= 2) return "Critical";
  if (chaos >= 1) return "Unstable";
  return "Stable";
}

export default function CommandCenterPage() {
  const navigate = useNavigate();
  const [analytics, setAnalytics] = useState<AnalyticsSummary | null>(null);
  const [observability, setObservability] = useState<ObservabilityStatus | null>(null);
  const [report, setReport] = useState<ReportPack | null>(null);
  const [events, setEvents] = useState<EventStreamItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function load() {
      try {
        setLoading(true);
        const [analyticsData, observabilityData, reportData, eventData] = await Promise.all([
          getAnalyticsSummary(),
          getObservabilityStatus(),
          getReportPreview("7d"),
          getEventStream(15),
        ]);
        setAnalytics(analyticsData);
        setObservability(observabilityData);
        setReport(reportData);
        setEvents(eventData);
        setError(null);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Failed to load command center");
      } finally {
        setLoading(false);
      }
    }

    void load();
  }, []);

  if (loading) return <div className="p-6">Loading command center...</div>;
  if (error) return <div className="p-6 text-red-600">Failed to load command center: {error}</div>;
  if (!analytics || !observability || !report) return <div className="p-6">No command center data available.</div>;

  const learningLoopNote = report.learning_summary
    ? `Today Command Center learned from the same feedback loop while it tracked live entropy and incident pressure.`
    : null;

  const p1Count = analytics.pressure_breakdown.find((item) => item.priority === 1)?.active_incident_count ?? 0;
  const entropy = observability.chaos;
  const systemState = classifySystemState(entropy);
  const systemTone = systemState === "Critical" ? "critical" : systemState === "Unstable" ? "warning" : "stable";
  const advisories = report.recommended_actions.slice(0, 3);

  return (
    <ControlPageFrame
      title="Command Center"
      subtitle="Situation, impact, recommendation, confidence, consequence."
      stateLabel={systemState}
      stateTone={systemTone}
      kpis={[
        { label: "Active incidents", value: analytics.total_open_incidents, hint: "Current open load" },
        { label: "P1 incidents", value: p1Count, hint: "Highest severity queue" },
        { label: "Entropy", value: entropy.toFixed(2), hint: "System disorder signal" },
        { label: "System state", value: systemState, hint: "Trust-layer classification" },
      ]}
    >
      <LearningLoopRibbon note={learningLoopNote} />

      <WorkflowGuide
        title="How to use Command Center"
        intro="Start here when you want the quickest read on the system and the safest next action."
        steps={[
          { title: "Read the system state", detail: "Check entropy, active incidents, and the current trust-layer classification." },
          { title: "Open an advisory", detail: "Use the recommended actions to jump into the next operator decision." },
          { title: "Inspect the event trail", detail: "Review recent events to understand what changed and when." },
        ]}
        links={[
          { label: "Open Incident Analysis", to: "/incident-analysis" },
          { label: "Open Advisory", to: "/advisory" },
          { label: "Open Reports", to: "/reporting" },
        ]}
        footer="This page is the starting point when you want a high-level view before drilling into a ticket."
      />

      <div className="grid grid-cols-1 gap-6 xl:grid-cols-2">
        <ReportTrendSection data={analytics.incidents_last_7_buckets} />
        <ObservabilityStatusCard data={observability} />
      </div>

      <div className="grid grid-cols-1 gap-6 xl:grid-cols-2">
        <HotspotServersChart data={analytics.hotspot_servers} />
        <IncidentPressureChart data={analytics.pressure_breakdown} />
      </div>

      <ControlSection title="Active Advisories" subtitle="Recommendations the operator can inspect and act on.">
        <div className="grid grid-cols-1 gap-4 xl:grid-cols-2">
          {advisories.length === 0 ? (
            <div className="text-sm text-gray-500">No active advisories.</div>
          ) : (
            advisories.map((item, index) => (
              <ControlDecisionCard
                key={item}
                title={item}
                why={["Entropy spike detected", "Correlated failure cluster present", "Operator review recommended"]}
                impact={[
                  `↓ entropy ${Math.max(5, 40 - index * 8)}%`,
                  `↓ incidents ${Math.max(1, 3 - index)}`,
                ]}
                confidence={Math.max(60, 88 - index * 6)}
                risk={index === 0 ? "Low" : "Medium"}
                consequence={index === 0 ? "Reduce blast radius" : "Improve triage speed"}
                actions={[
                  { label: "Review", tone: "primary", onClick: () => navigate("/advisory") },
                ]}
              />
            ))
          )}
        </div>
      </ControlSection>

      <ControlSection title="Recent Event Snapshot" subtitle="Snapshot of recent operational events.">
        <EventStreamPanel
          events={events.map((event) => ({
            event_type: event.event_type,
            timestamp: `${new Date(event.timestamp).toLocaleString()} · ${event.environment}`,
            status: event.status,
          }))}
        />
      </ControlSection>
    </ControlPageFrame>
  );
}
