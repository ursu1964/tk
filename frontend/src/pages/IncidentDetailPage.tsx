import { useCallback, useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { getIncidentDecision } from "../api/decisions";
import { getIncident } from "../api/incidents";
import Header from "../components/layout/Header";
import IncidentBreachRiskCard from "../components/incidents/IncidentBreachRiskCard";
import IncidentControlPanel from "../components/incidents/IncidentControlPanel";
import IncidentDecisionPanel from "../components/incidents/IncidentDecisionPanel";
import IncidentDetailPanel from "../components/incidents/IncidentDetailPanel";
import IncidentCorrelationConfidenceSection from "../components/incidents/IncidentCorrelationConfidenceSection";
import IncidentSummaryCards from "../components/incidents/IncidentSummaryCards";
import IncidentRelatedApplicationsSection from "../components/incidents/IncidentRelatedApplicationsSection";
import IncidentRelatedEventsSection from "../components/incidents/IncidentRelatedEventsSection";
import IncidentRelatedServersSection from "../components/incidents/IncidentRelatedServersSection";
import IncidentSlaStatusSection from "../components/incidents/IncidentSlaStatusSection";
import { isAutonomyRuntimeEvent, useRuntimeEvents } from "../hooks/useRuntimeEvents";
import { hasRouteId, missingRouteIdMessage } from "../lib/detailLoadGuards";
import type { IncidentDecision } from "../types/decision";
import type { IncidentDetailRead } from "../types/incident";

export default function IncidentDetailPage() {
  const navigate = useNavigate();
  const { incidentId } = useParams();
  const [incident, setIncident] = useState<IncidentDetailRead | null>(null);
  const [decision, setDecision] = useState<IncidentDecision | null>(null);
  const [loading, setLoading] = useState(true);
  const [decisionLoading, setDecisionLoading] = useState(true);
  const [decisionError, setDecisionError] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function load() {
      if (!hasRouteId(incidentId)) {
        setIncident(null);
        setError(missingRouteIdMessage("Incident"));
        setLoading(false);
        return;
      }
      try {
        setLoading(true);
        const result = await getIncident(incidentId);
        setIncident(result);
        setError(null);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Failed to load incident detail");
        setIncident(null);
      } finally {
        setLoading(false);
      }
    }

    void load();
  }, [incidentId]);

  const loadDecision = useCallback(async () => {
    if (!hasRouteId(incidentId)) {
      setDecision(null);
      setDecisionError(missingRouteIdMessage("Incident"));
      setDecisionLoading(false);
      return;
    }
    try {
      setDecisionLoading(true);
      const result = await getIncidentDecision(incidentId);
      setDecision(result);
      setDecisionError(null);
    } catch (err) {
      setDecisionError(err instanceof Error ? err.message : "Failed to load incident decision");
      setDecision(null);
    } finally {
      setDecisionLoading(false);
    }
  }, [incidentId]);

  useEffect(() => {
    void loadDecision();
  }, [loadDecision]);

  useRuntimeEvents(
    useCallback(
      (event) => {
        if (!isAutonomyRuntimeEvent(event.event_type) && event.event_type !== "DecisionReady") return;
        const eventIncidentId = String(event.anchors?.incident_id ?? event.data?.incident_id ?? "");
        if (!incidentId || !eventIncidentId || eventIncidentId !== incidentId) return;
        void loadDecision();
      },
      [incidentId, loadDecision],
    ),
  );

  if (loading) return <div>Loading incident detail...</div>;
  if (error) return <div className="text-red-600">{error}</div>;
  if (!incident) return <div>Incident not found.</div>;

  const forecastScenario =
    incident.priority && incident.priority <= 1
      ? "cascade_failure"
      : incident.priority && incident.priority >= 3
        ? "silent_degradation"
        : "false_positive_storm";
  const forecastSteps = incident.priority && incident.priority <= 1 ? 10 : incident.priority && incident.priority >= 3 ? 6 : 8;
  const forecastChaosIntensity = incident.priority && incident.priority <= 1 ? "0.7" : incident.priority && incident.priority >= 3 ? "0.35" : "0.55";

  return (
    <div className="page-frame" style={{ display: "grid", gap: "1.5rem" }}>
      <Header
        title={`Incident Detail: ${incident.number}`}
        subtitle="Detailed operational view of incident metadata, timing, and diagnostic context."
        eyebrow="Ticket detail workspace"
      />
      <div className="flex flex-wrap gap-3">
        <button
          type="button"
          onClick={() =>
            navigate(
              `/forecasting?incidentId=${encodeURIComponent(incident.sys_id)}&scenarioCode=${encodeURIComponent(forecastScenario)}&steps=${forecastSteps}&chaosIntensity=${forecastChaosIntensity}`,
            )
          }
          className="button-primary"
        >
          Open Forecasting
        </button>
      </div>
      <IncidentSummaryCards incident={incident} />
      <IncidentDecisionPanel incidentId={incident.sys_id} decision={decision} loading={decisionLoading} error={decisionError} />
      <IncidentControlPanel incidentId={incident.sys_id} decision={decision} />
      <IncidentDetailPanel incident={incident} />
      <div className="grid grid-cols-1 gap-6 xl:grid-cols-3">
        <IncidentSlaStatusSection sla={incident.sla} />
        <IncidentBreachRiskCard breachRisk={incident.breach_risk} />
        <IncidentCorrelationConfidenceSection items={incident.correlation_confidence} />
      </div>
      <div className="grid grid-cols-1 gap-6 xl:grid-cols-3">
        <IncidentRelatedServersSection servers={incident.related_servers} />
        <IncidentRelatedApplicationsSection applications={incident.related_applications} />
        <IncidentRelatedEventsSection events={incident.related_events} />
      </div>
    </div>
  );
}
