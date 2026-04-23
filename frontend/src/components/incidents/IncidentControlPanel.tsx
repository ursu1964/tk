import { useCallback, useEffect, useMemo, useState } from "react";
import { executeControlAction, getControlStatus } from "../../api/control";
import { ControlSection, ControlTimeline, ControlStateBadge } from "../control";
import { isAutonomyRuntimeEvent, useRuntimeEvents } from "../../hooks/useRuntimeEvents";
import type { ControlTimelineItem } from "../../control/contracts";
import type { IncidentDecision } from "../../types/decision";
import type { ControlStatus } from "../../types/control";

type Props = {
  incidentId: string;
  decision: IncidentDecision | null;
};

function toneForStatus(status?: string | null) {
  const normalized = String(status ?? "").toLowerCase();
  if (normalized === "completed" || normalized === "success" || normalized === "executed" || normalized === "rolled_back") return "stable";
  if (normalized === "manual_required" || normalized === "rejected_canary" || normalized === "pending_approval") return "warning";
  if (normalized === "failed" || normalized === "degraded") return "critical";
  return "neutral";
}

export default function IncidentControlPanel({ incidentId, decision }: Props) {
  const [status, setStatus] = useState<ControlStatus | null>(null);
  const [loading, setLoading] = useState(true);
  const [running, setRunning] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const refresh = useCallback(async () => {
    try {
      setLoading(true);
      setStatus(await getControlStatus(incidentId));
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load control status");
    } finally {
      setLoading(false);
    }
  }, [incidentId]);

  useEffect(() => {
    void refresh();
  }, [refresh]);

  useRuntimeEvents(
    useCallback(
      (event) => {
        if (!isAutonomyRuntimeEvent(event.event_type)) return;
        const eventIncidentId = String(event.anchors?.incident_id ?? event.data?.incident_id ?? "");
        if (!eventIncidentId || eventIncidentId !== incidentId) return;
        void refresh().catch((err) => {
          setError(err instanceof Error ? err.message : "Failed to refresh control status");
        });
      },
      [incidentId, refresh],
    ),
  );

  const latest = status?.latest ?? null;
  const recommendedAction = decision?.recommended_action ?? latest?.action ?? "restart_service";
  const latestTone = toneForStatus(latest?.status);
  const historyItems: ControlTimelineItem[] = useMemo(
    () =>
      (status?.history ?? []).slice(0, 6).map((item) => ({
        id: item.id,
        title: `${item.action} · ${item.mode}`,
        detail: `${item.status} · canary ${item.canary_passed ? "passed" : "failed"} · rollback ${item.rollback_triggered ? "yes" : "no"} · reward ${item.reward.toFixed(2)}`,
        timestamp: item.created_at,
        tone: toneForStatus(item.status),
      })),
    [status],
  );

  async function handleExecute() {
    try {
      setRunning(true);
      await executeControlAction({
        incident_id: incidentId,
        action: recommendedAction,
        context: {
          ...(decision?.execution_context ?? {}),
          incident_id: incidentId,
        },
      });
      await refresh();
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to execute control action");
    } finally {
      setRunning(false);
    }
  }

  return (
    <ControlSection
      title="Control Layer"
      subtitle="Controlled execution, canary gating, rollback tracking, and live runtime feedback."
    >
      <div className="space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-slate-200 bg-white p-4">
          <div className="space-y-1">
            <div className="text-sm text-slate-500">Recommended Action</div>
            <div className="text-lg font-semibold text-slate-900">{recommendedAction}</div>
            <div className="text-sm text-slate-500">
              {decision?.approval_required ? "Approval may be required before autonomous execution." : "Eligible for controlled execution when policy allows."}
            </div>
          </div>
          <div className="flex flex-wrap items-center gap-2">
            <ControlStateBadge label={latest?.status ?? "idle"} tone={latestTone} />
            <button
              type="button"
              onClick={() => void handleExecute()}
              disabled={running}
              className="rounded-xl border border-gray-900 bg-gray-900 px-4 py-2 text-sm font-medium text-white disabled:cursor-not-allowed disabled:opacity-60"
            >
              {running ? "Executing..." : "Execute Control"}
            </button>
            <button
              type="button"
              onClick={() => void refresh()}
              className="rounded-xl border border-slate-300 bg-white px-4 py-2 text-sm font-medium text-slate-700"
            >
              Refresh
            </button>
          </div>
        </div>

        {error ? <div className="rounded-xl border border-amber-300 bg-amber-50 px-4 py-3 text-sm text-amber-900">{error}</div> : null}

        {loading ? (
          <div className="text-sm text-slate-500">Loading control status...</div>
        ) : (
          <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
            <div className="rounded-2xl border bg-white p-4">
              <div className="text-sm text-slate-500">Mode</div>
              <div className="mt-1 text-lg font-semibold">{latest?.mode ?? "n/a"}</div>
            </div>
            <div className="rounded-2xl border bg-white p-4">
              <div className="text-sm text-slate-500">Canary</div>
              <div className="mt-1 text-lg font-semibold">{latest ? (latest.canary_passed ? "passed" : "not passed") : "n/a"}</div>
            </div>
            <div className="rounded-2xl border bg-white p-4">
              <div className="text-sm text-slate-500">Rollback</div>
              <div className="mt-1 text-lg font-semibold">{latest ? (latest.rollback_triggered ? "triggered" : "not triggered") : "n/a"}</div>
            </div>
            <div className="rounded-2xl border bg-white p-4">
              <div className="text-sm text-slate-500">Reward</div>
              <div className="mt-1 text-lg font-semibold">{latest?.reward?.toFixed(2) ?? "n/a"}</div>
            </div>
            <div className="rounded-2xl border bg-white p-4">
              <div className="text-sm text-slate-500">Status</div>
              <div className="mt-1 text-lg font-semibold">{latest?.status ?? "idle"}</div>
            </div>
            <div className="rounded-2xl border bg-white p-4">
              <div className="text-sm text-slate-500">Created</div>
              <div className="mt-1 text-lg font-semibold">{latest?.created_at ? new Date(latest.created_at).toLocaleString() : "n/a"}</div>
            </div>
          </div>
        )}

        <ControlSection title="Control History" subtitle="Recent control actions for this incident.">
          <ControlTimeline items={historyItems} />
        </ControlSection>
      </div>
    </ControlSection>
  );
}
