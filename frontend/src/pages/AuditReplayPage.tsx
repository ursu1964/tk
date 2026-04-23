import { useEffect, useState } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";
import { ControlPageFrame, ControlSection, ControlTimeline } from "../components/control";
import DeadLetterQueueCard from "../components/reports/DeadLetterQueueCard";
import ReplayHistoryCard from "../components/reports/ReplayHistoryCard";
import { getDeadLetters, getAutonomyHistory } from "../api/reports";
import { getEventCatalog, getEventStream, type EventStreamItem } from "../api/events";
import { getPredictiveRun, getPredictiveRuns } from "../api/predictive";
import type { DeadLetterRecord, AutonomyHistory } from "../types/report";
import type { PredictiveRun } from "../types/predictive";

function displayScenarioName(code: string) {
  return code
    .split("_")
    .filter(Boolean)
    .map((part) => part.charAt(0).toUpperCase() + part.slice(1))
    .join(" ");
}

export default function AuditReplayPage() {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const [deadLetters, setDeadLetters] = useState<DeadLetterRecord[]>([]);
  const [history, setHistory] = useState<AutonomyHistory | null>(null);
  const [events, setEvents] = useState<EventStreamItem[]>([]);
  const [catalog, setCatalog] = useState<Record<string, string[]>>({});
  const [predictiveRuns, setPredictiveRuns] = useState<PredictiveRun[]>([]);
  const [selectedPredictiveRun, setSelectedPredictiveRun] = useState<PredictiveRun | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function load() {
      try {
        setLoading(true);
        const [dlq, hist, stream, eventCatalog] = await Promise.all([
          getDeadLetters(),
          getAutonomyHistory(),
          getEventStream(20),
          getEventCatalog("core"),
        ]);
        setDeadLetters(dlq);
        setHistory(hist);
        setEvents(stream);
        setCatalog(eventCatalog);
        setPredictiveRuns(await getPredictiveRuns(undefined, 5));
        const predictiveRunId = searchParams.get("predictiveRunId");
        setSelectedPredictiveRun(predictiveRunId ? await getPredictiveRun(predictiveRunId) : null);
        setError(null);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Failed to load audit replay");
      } finally {
        setLoading(false);
      }
    }

    void load();
  }, [searchParams]);

  if (loading) return <div className="p-6">Loading audit and replay...</div>;
  if (error) return <div className="p-6 text-red-600">Failed to load audit replay: {error}</div>;

  return (
    <ControlPageFrame
      title="Audit & Replay"
      subtitle="Decision history, event lineage, and dead-letter visibility."
      stateLabel="Traceable"
      stateTone="stable"
      kpis={[
        { label: "Core events", value: Object.values(catalog).flat().length },
        { label: "Dead letters", value: deadLetters.length },
        { label: "Approvals", value: history?.approvals.length ?? 0 },
        { label: "Audit events", value: events.length },
      ]}
    >
      <div className="grid grid-cols-1 gap-6 xl:grid-cols-2">
        <DeadLetterQueueCard items={deadLetters} />
        <ReplayHistoryCard items={history?.events ?? []} />
      </div>

      {selectedPredictiveRun ? (
        <ControlSection title="Selected Predictive Replay" subtitle="Jumped from the forecasting layer into this audit record.">
          <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
            <div className="rounded-2xl border border-gray-200 bg-white p-4">
              <div className="text-sm text-gray-500">Incident</div>
              <div className="mt-1 text-lg font-semibold">{selectedPredictiveRun.incident_id}</div>
            </div>
            <div className="rounded-2xl border border-gray-200 bg-white p-4">
              <div className="text-sm text-gray-500">Scenario</div>
              <div className="mt-1 text-lg font-semibold">{selectedPredictiveRun.scenario_code}</div>
              <div className="mt-2 text-xs uppercase tracking-wide text-gray-500">
                Classified as {displayScenarioName(selectedPredictiveRun.scenario_code)}
              </div>
            </div>
            <div className="rounded-2xl border border-gray-200 bg-white p-4">
              <div className="text-sm text-gray-500">Run Time</div>
              <div className="mt-1 text-lg font-semibold">{new Date(selectedPredictiveRun.created_at).toLocaleString()}</div>
            </div>
          </div>
          {selectedPredictiveRun.scenario_description ? (
            <div className="mt-4 rounded-2xl border border-gray-200 bg-white p-4">
              <div className="text-sm text-gray-500">Natural Language Scenario</div>
              <div className="mt-1 text-sm text-gray-700">{selectedPredictiveRun.scenario_description}</div>
            </div>
          ) : null}
          <div className="mt-4">
            <ControlTimeline
              items={(selectedPredictiveRun.baseline_forecast.points ?? []).slice(0, 3).map((point) => {
                const scenarioPoint = selectedPredictiveRun.forecast.points[point.step - 1];
                const delta = (scenarioPoint?.value ?? point.value) - point.value;
                return {
                  id: `replay-${selectedPredictiveRun.id}-${point.step}`,
                  title: `Step ${point.step}`,
                  detail: `Baseline ${point.value.toFixed(2)} · Scenario ${(scenarioPoint?.value ?? point.value).toFixed(2)} · Δ ${delta >= 0 ? "+" : ""}${delta.toFixed(2)}`,
                  tone: "neutral" as const,
                };
              })}
            />
          </div>
          <div className="mt-4 flex flex-wrap gap-3">
            <button
              type="button"
              onClick={() =>
                navigate(
                  `/forecasting?incidentId=${encodeURIComponent(selectedPredictiveRun.incident_id)}&scenarioCode=${encodeURIComponent(selectedPredictiveRun.scenario_code)}&steps=${encodeURIComponent(String(selectedPredictiveRun.steps))}&chaosIntensity=${encodeURIComponent(String(selectedPredictiveRun.chaos_intensity))}&predictiveRunId=${encodeURIComponent(selectedPredictiveRun.id)}&scenarioDescription=${encodeURIComponent(selectedPredictiveRun.scenario_description ?? "")}`,
                )
              }
              className="rounded-xl border border-gray-900 bg-gray-900 px-4 py-2 text-sm font-medium text-white"
            >
              Open in Forecasting
            </button>
            <button
              type="button"
              onClick={() => navigate(`/predictive-runs/${encodeURIComponent(selectedPredictiveRun.id)}`)}
              className="rounded-xl border border-gray-200 bg-white px-4 py-2 text-sm font-medium text-gray-700"
            >
              Open Run Detail
            </button>
          </div>
        </ControlSection>
      ) : null}

      <ControlSection title="Predictive Replay" subtitle="Previously stored incident-scoped forecast runs.">
        <div className="space-y-3">
          {predictiveRuns.length === 0 ? (
            <div className="text-sm text-gray-500">No predictive runs stored yet.</div>
          ) : (
            predictiveRuns.map((run) => (
              <button
                key={run.id}
                type="button"
                onClick={() => navigate(`/predictive-runs/${encodeURIComponent(run.id)}`)}
                className="w-full rounded-2xl border border-gray-200 bg-white p-4 text-left transition hover:bg-gray-50"
              >
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="font-medium">{run.scenario_code}</div>
                  <div className="text-xs text-gray-500">{new Date(run.created_at).toLocaleString()}</div>
                </div>
                <div className="mt-2 flex flex-wrap gap-2 text-[11px] uppercase tracking-wide">
                  <span className="rounded-full border border-gray-200 bg-gray-50 px-2 py-1 text-gray-600">
                    Classified as {displayScenarioName(run.scenario_code)}
                  </span>
                  {run.scenario_description ? (
                    <span className="rounded-full border border-gray-200 bg-gray-50 px-2 py-1 text-gray-600">
                      From text
                    </span>
                  ) : null}
                </div>
                <div className="mt-2 grid grid-cols-1 gap-2 text-sm text-gray-600 md:grid-cols-3">
                  <div>Incident: {run.incident_id}</div>
                  <div>Trend: {run.forecast.trend}</div>
                  <div>Peak: {run.forecast.peak.toFixed(2)}</div>
                </div>
                {run.scenario_description ? (
                  <div className="mt-2 rounded-xl border border-gray-200 bg-gray-50 p-3 text-xs text-gray-600">
                    {run.scenario_description}
                  </div>
                ) : null}
              </button>
            ))
          )}
        </div>
      </ControlSection>

      <ControlSection title="Event Lineage Snapshot" subtitle="A compact trace of the most recent audit events.">
        <ControlTimeline
          items={events.slice(0, 12).map((event) => ({
            id: event.id,
            title: event.event_type,
            detail: `${new Date(event.timestamp).toLocaleString()} · ${event.environment} · ${
              Object.entries(event.anchors)
                .filter(([, value]) => value)
                .map(([key, value]) => `${key}=${String(value)}`)
                .join(", ") || "no anchors"
            }`,
            tone: event.status === "failed" ? "critical" : event.status === "completed" ? "stable" : "neutral",
          }))}
        />
      </ControlSection>
    </ControlPageFrame>
  );
}
