import { useEffect, useMemo, useState } from "react";
import { requestAgentRollback } from "../../api/rollout";
import type { RolloutSnapshot } from "../../types/rollout";
import type { AgentRollbackResult } from "../../types/report";
import Panel from "../../components/shared/Panel";
import MetricCard from "../../components/shared/MetricCard";
import StatusPill from "../../components/shared/StatusPill";
import EmptyState from "../../components/shared/EmptyState";
import { loadRolloutSnapshot } from "../../api/rollout";

function toneFromBool(value: boolean | undefined | null) {
  if (value === true) return "stable" as const;
  if (value === false) return "critical" as const;
  return "neutral" as const;
}

function decisionTone(decision?: string | null) {
  if (decision === "ALLOW") return "stable" as const;
  if (decision === "BLOCK") return "critical" as const;
  return "warning" as const;
}

export default function RolloutMonitor() {
  const [snapshot, setSnapshot] = useState<RolloutSnapshot | null>(null);
  const [rollbackResult, setRollbackResult] = useState<AgentRollbackResult | null>(null);
  const [action, setAction] = useState("restart_service");
  const [notes, setNotes] = useState("Controlled rollback rehearsal from rollout monitor");
  const [loading, setLoading] = useState(true);
  const [actioning, setActioning] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [lastRefreshAt, setLastRefreshAt] = useState<string | null>(null);

  const refresh = async () => {
    try {
      const result = await loadRolloutSnapshot();
      setSnapshot(result);
      setLastRefreshAt(new Date().toISOString());
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load rollout snapshot");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void refresh();
    const interval = window.setInterval(() => void refresh(), 15000);
    return () => window.clearInterval(interval);
  }, []);

  const healthReady = snapshot?.runtime_health?.ready ?? false;
  const gateDecision = snapshot?.promotion_gate?.release_gate_decision ?? null;
  const rolloutReady = snapshot?.live_rollout_proof?.ready ?? false;
  const observabilityReady = snapshot?.observability_verification?.ready ?? false;

  const rolloutChecks = useMemo(() => {
    const checks = [
      ...(snapshot?.deployment_rehearsal?.checks ?? []),
      ...(snapshot?.rollout_rehearsal?.checks ?? []),
      ...(snapshot?.live_rollout_proof?.checks ?? []),
      ...(snapshot?.observability_verification?.checks ?? []),
      ...(snapshot?.production_verification?.checks ?? []),
    ];
    return checks;
  }, [snapshot]);

  async function handleRollback() {
    try {
      setActioning(true);
      const result = await requestAgentRollback({
        action_id: crypto.randomUUID(),
        execution_id: crypto.randomUUID(),
        action,
        actor: "rollout-monitor",
        reason: notes,
        context: {
          source: "rollout-monitor",
          rollout_gate: gateDecision,
        },
      });
      setRollbackResult(result);
      setError(null);
      await refresh();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to request rollback");
    } finally {
      setActioning(false);
    }
  }

  if (loading && !snapshot) {
    return <div className="p-6">Loading rollout monitor...</div>;
  }

  if (error && !snapshot) {
    return <div className="p-6 text-red-600">Failed to load rollout monitor: {error}</div>;
  }

  if (!snapshot) {
    return <EmptyState title="No rollout data available" description="The cluster or health APIs returned no rollout snapshot." />;
  }

  return (
    <div className="space-y-6">
      <Panel title="Rollout Monitor" subtitle="Live deployment health, gate verdict, observability, and rollback evidence." action={<StatusPill label={gateDecision ?? "n/a"} tone={decisionTone(gateDecision)} />}>
        <div className="grid grid-cols-1 gap-3 md:grid-cols-4">
          <MetricCard label="Runtime ready" value={healthReady ? "Yes" : "No"} />
          <MetricCard label="Gate verdict" value={gateDecision ?? "n/a"} />
          <MetricCard label="Rollout ready" value={rolloutReady ? "Yes" : "No"} />
          <MetricCard label="Observability" value={observabilityReady ? "Yes" : "No"} />
        </div>
        <div className="mt-4 text-xs text-gray-500">Last refresh: {lastRefreshAt ? new Date(lastRefreshAt).toLocaleString() : "n/a"}</div>
      </Panel>

      <div className="grid grid-cols-1 gap-6 xl:grid-cols-2">
        <Panel title="Deployment / rollout proof" subtitle="Kubernetes readiness and rehearsal status.">
          <div className="space-y-2 text-sm text-gray-700">
            <div className="rounded-xl border p-3">
              Deployment readiness: {snapshot.deployment_readiness?.release_gate_decision ?? "n/a"}
            </div>
            <div className="rounded-xl border p-3">
              Rollout rehearsal: {snapshot.rollout_rehearsal?.ready ? "ready" : "not ready"}
            </div>
            <div className="rounded-xl border p-3">
              Live rollout proof: {snapshot.live_rollout_proof?.release_gate_decision ?? "n/a"}
            </div>
            <div className="rounded-xl border p-3">
              Rollback verification: {snapshot.live_rollout_proof?.rollback?.status ?? "n/a"}
            </div>
          </div>
        </Panel>

        <Panel title="Health endpoints" subtitle="Cluster health as a live control surface.">
          <div className="grid grid-cols-2 gap-3 md:grid-cols-4">
            <MetricCard label="/health/live" value={snapshot.runtime_health?.live ? "PASS" : "FAIL"} />
            <MetricCard label="/health/ready" value={snapshot.runtime_health?.ready ? "PASS" : "FAIL"} />
            <MetricCard label="/health/observability" value={snapshot.observability_verification?.ready ? "PASS" : "FAIL"} />
            <MetricCard label="/health/promotion-gate" value={snapshot.promotion_gate?.release_gate_decision ?? "n/a"} />
          </div>
          <div className="mt-4 space-y-2">
            {snapshot.runtime_health?.details?.length ? (
              snapshot.runtime_health.details.map((item) => (
                <div key={item} className="rounded-xl border p-3 text-sm text-gray-700">
                  {item}
                </div>
              ))
            ) : (
              <EmptyState title="No health detail rows" />
            )}
          </div>
        </Panel>
      </div>

      <div className="grid grid-cols-1 gap-6 xl:grid-cols-2">
        <Panel title="Observability" subtitle="Prometheus, Grafana, and alerting in the deployed environment.">
          <div className="grid grid-cols-1 gap-3 md:grid-cols-3">
            <MetricCard label="Prometheus" value={snapshot.observability_verification?.prometheus.ready ? "READY" : "NOT READY"} />
            <MetricCard label="Grafana" value={snapshot.observability_verification?.dashboard.dashboard_ready ? "READY" : "NOT READY"} />
            <MetricCard label="Alerts" value={snapshot.observability_verification?.alerts.alerts_ready ? "READY" : "NOT READY"} />
          </div>
          <div className="mt-4 space-y-2">
            {snapshot.observability_verification?.checks?.map((item) => (
              <div key={item} className="rounded-xl border p-3 text-sm text-gray-700">
                {item}
              </div>
            ))}
          </div>
        </Panel>

        <Panel title="Controlled rollback" subtitle="Request a bounded rollback action and record the response.">
          <div className="grid grid-cols-1 gap-3 md:grid-cols-2">
            <label className="space-y-2 text-sm font-medium text-gray-700">
              <div>Action</div>
              <select className="w-full rounded-xl border px-3 py-2" value={action} onChange={(event) => setAction(event.target.value)}>
                <option value="restart_service">restart_service</option>
                <option value="scale_resource">scale_resource</option>
                <option value="change_freeze">change_freeze</option>
              </select>
            </label>
            <label className="space-y-2 text-sm font-medium text-gray-700">
              <div>Reason</div>
              <input className="w-full rounded-xl border px-3 py-2" value={notes} onChange={(event) => setNotes(event.target.value)} />
            </label>
          </div>
          <div className="mt-4 flex flex-wrap gap-3">
            <button
              type="button"
              onClick={handleRollback}
              disabled={actioning}
              className="rounded-xl border px-4 py-2 text-sm font-medium disabled:opacity-50"
            >
              {actioning ? "Requesting..." : "Request Rollback"}
            </button>
            <button type="button" onClick={refresh} className="rounded-xl border px-4 py-2 text-sm font-medium">
              Refresh
            </button>
          </div>
          {rollbackResult ? (
            <div className="mt-4 space-y-2 rounded-xl border p-3 text-sm">
              <div className="font-medium">Rollback status: {rollbackResult.status}</div>
              <div>Verification: {JSON.stringify(rollbackResult.verification, null, 2)}</div>
              <div>Result: {JSON.stringify(rollbackResult.result, null, 2)}</div>
            </div>
          ) : (
            <EmptyState title="No rollback executed yet" description="Use the request button to capture a rollback result." />
          )}
        </Panel>
      </div>

      <Panel title="Evidence trail" subtitle="Rehearsal, rollout, and verification checks extracted from the live snapshot.">
        <div className="grid grid-cols-1 gap-3 md:grid-cols-2">
          {rolloutChecks.length ? (
            rolloutChecks.map((item) => (
              <div key={item} className="rounded-xl border p-3 text-sm text-gray-700">
                {item}
              </div>
            ))
          ) : (
            <EmptyState title="No rollout checks" />
          )}
        </div>
        {snapshot.live_rollout_proof?.rollback?.message ? (
          <div className="mt-4 rounded-xl border border-slate-200 bg-slate-50 p-3 text-sm text-gray-700">
            Live rollback result: {snapshot.live_rollout_proof.rollback.message}
          </div>
        ) : null}
      </Panel>
    </div>
  );
}
