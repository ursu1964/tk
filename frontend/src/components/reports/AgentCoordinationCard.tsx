import type { AgentDashboard } from "../../types/report";

function getHeartbeatFreshness(heartbeats: AgentDashboard["heartbeats"]) {
  if (heartbeats.length === 0) {
    return {
      label: "No heartbeat",
      tone: "text-gray-600 border-gray-200 bg-gray-50",
      detail: "Refresh required",
    };
  }

  const latest = [...heartbeats].sort((a, b) => new Date(b.observed_at).getTime() - new Date(a.observed_at).getTime())[0];
  const ageMs = Date.now() - new Date(latest.observed_at).getTime();
  const ageMinutes = ageMs / (1000 * 60);

  if (ageMinutes < 6) {
    return {
      label: "Heartbeat fresh",
      tone: "text-emerald-700 border-emerald-200 bg-emerald-50",
      detail: `Updated ${new Date(latest.observed_at).toLocaleTimeString()}`,
    };
  }

  if (ageMinutes < 15) {
    return {
      label: "Heartbeat aging",
      tone: "text-amber-700 border-amber-200 bg-amber-50",
      detail: `Updated ${new Date(latest.observed_at).toLocaleTimeString()}`,
    };
  }

  return {
    label: "Heartbeat stale",
    tone: "text-red-700 border-red-200 bg-red-50",
    detail: `Updated ${new Date(latest.observed_at).toLocaleTimeString()}`,
  };
}

function getRoleHeartbeatFreshness(heartbeatAt?: string | null, status?: string) {
  if (!heartbeatAt) {
    return {
      label: "No heartbeat",
      tone: "text-gray-600 border-gray-200 bg-gray-50",
    };
  }

  if (status === "offline") {
    return {
      label: "Offline",
      tone: "text-red-700 border-red-200 bg-red-50",
    };
  }

  const ageMs = Date.now() - new Date(heartbeatAt).getTime();
  const ageMinutes = ageMs / (1000 * 60);

  if (ageMinutes < 6) {
    return {
      label: "Fresh",
      tone: "text-emerald-700 border-emerald-200 bg-emerald-50",
    };
  }

  if (ageMinutes < 15) {
    return {
      label: "Aging",
      tone: "text-amber-700 border-amber-200 bg-amber-50",
    };
  }

  return {
    label: "Stale",
    tone: "text-red-700 border-red-200 bg-red-50",
  };
}

type Props = {
  data: AgentDashboard | null;
  onLoad: () => void;
  onTrigger: () => void;
  onPing: () => void;
};

export default function AgentCoordinationCard({ data, onLoad, onTrigger, onPing }: Props) {
  const freshness = data ? getHeartbeatFreshness(data.heartbeats) : null;
  const lastRefreshed = data?.heartbeats.length
    ? new Date(
        [...data.heartbeats].sort((a, b) => new Date(b.observed_at).getTime() - new Date(a.observed_at).getTime())[0].observed_at,
      )
    : null;

  return (
    <section className="rounded-2xl border bg-white p-5 shadow-sm">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex flex-wrap items-center gap-3">
          <h2 className="text-lg font-semibold">Multi-Agent Coordination</h2>
          {freshness ? (
            <div className={`rounded-full border px-3 py-1 text-xs font-medium ${freshness.tone}`}>
              {freshness.label}
              <span className="ml-2 font-normal opacity-80">{freshness.detail}</span>
            </div>
          ) : null}
          {lastRefreshed ? (
            <div className="rounded-full border border-gray-200 bg-white px-3 py-1 text-xs text-gray-600">
              Last refreshed: {lastRefreshed.toLocaleString()}
            </div>
          ) : null}
        </div>
        <div className="flex flex-wrap gap-3">
          <button className="rounded-xl border px-4 py-2 text-sm font-medium" onClick={onLoad}>
            Load Agents
          </button>
          <button className="rounded-xl border px-4 py-2 text-sm font-medium" onClick={onPing}>
            Refresh Heartbeats
          </button>
          <button className="rounded-xl border px-4 py-2 text-sm font-medium" onClick={onTrigger}>
            Trigger Coordination
          </button>
        </div>
      </div>

      {!data ? (
        <div className="mt-4 text-sm text-gray-500">No agent coordination data loaded.</div>
      ) : (
        <div className="mt-4 space-y-4">
          <div className="rounded-xl border bg-[var(--surface-soft)] p-3 text-sm text-[var(--text-muted)]">
            <div className="font-semibold text-[var(--text)]">What this means</div>
            <div className="mt-1">
              These agents are the different roles behind the scenes. Fresh heartbeats mean the coordination stack is alive; stale or
              missing heartbeats mean a role may not be participating in the decision flow right now.
            </div>
            <div className="mt-1">
              In practice, more active agents and healthier heartbeats usually mean better coverage when the system is under pressure.
            </div>
          </div>
          <div className="rounded-xl border border-dashed border-slate-300 bg-slate-50 p-3 text-sm text-slate-700">
            <div className="font-semibold text-slate-900">Agent lifecycle</div>
            <pre className="mt-2 whitespace-pre-wrap font-mono text-xs leading-6 text-slate-600">{`signal / tick
  -> ObservabilityAgent
  -> DiagnosisAgent
  -> ForecastAgent
  -> DecisionAgent
  -> ExecutionAgent
  -> outcome / memory / audit trail`}</pre>
            <div className="mt-2 text-xs text-slate-600">
              A new signal wakes the stack, observability measures pressure and chaos, diagnosis checks likely causes, forecast predicts the next
              move, decision chooses candidate actions, and execution records the result.
            </div>
          </div>
          <div className="flex flex-wrap gap-2 text-xs">
            <span className="rounded-full border border-emerald-200 bg-emerald-50 px-2 py-1 text-emerald-700">Fresh</span>
            <span className="rounded-full border border-amber-200 bg-amber-50 px-2 py-1 text-amber-700">Aging</span>
            <span className="rounded-full border border-red-200 bg-red-50 px-2 py-1 text-red-700">Stale / Offline</span>
            <span className="rounded-full border border-gray-200 bg-gray-50 px-2 py-1 text-gray-600">No heartbeat</span>
          </div>

          <div className="grid grid-cols-2 gap-3 md:grid-cols-4">
            <div className="rounded-xl border p-3 text-sm">
              <div className="text-gray-500">Agents</div>
              <div className="mt-1 text-lg font-semibold">{data.total_agent_count}</div>
            </div>
            <div className="rounded-xl border p-3 text-sm">
              <div className="text-gray-500">Active</div>
              <div className="mt-1 text-lg font-semibold">{data.active_agent_count}</div>
            </div>
            <div className="rounded-xl border p-3 text-sm">
              <div className="text-gray-500">Messages</div>
              <div className="mt-1 text-lg font-semibold">{data.messages.length}</div>
            </div>
            <div className="rounded-xl border p-3 text-sm">
              <div className="text-gray-500">Approvals</div>
              <div className="mt-1 text-lg font-semibold">{data.pending_approvals.length}</div>
            </div>
          </div>

          <div className="rounded-xl border border-gray-200 bg-gray-50 p-3 text-sm text-gray-700">
            {data.active_agent_count < data.total_agent_count ? (
              <span>
                Coverage gap detected: {data.total_agent_count - data.active_agent_count} role(s) are idle or offline right now.
              </span>
            ) : (
              <span>All coordination roles are currently active.</span>
            )}
          </div>

          <div className="rounded-xl border p-4">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <div className="text-sm font-medium text-gray-700">Agent Roles</div>
                <div className="text-xs text-gray-500">Architect, programmer, debugger, analyst, and forecaster roles mapped from the live coordination stack.</div>
              </div>
              {data.speaking_now ? (
                <div className="rounded-full border border-gray-200 bg-gray-50 px-3 py-1 text-xs text-gray-600">
                  Speaking now: {data.speaking_now.source} · {data.speaking_now.message_type}
                </div>
              ) : null}
            </div>
            <div className="mt-4 grid grid-cols-1 gap-3 md:grid-cols-2 xl:grid-cols-3">
              {data.agents.map((agent) => (
                <div key={agent.agent} className="rounded-xl border p-3 text-sm">
                  <div className="flex items-center justify-between gap-2">
                    <div className="font-medium capitalize">{agent.role}</div>
                    <div
                      className={`rounded-full px-2 py-0.5 text-[11px] uppercase tracking-wide ${
                        agent.status === "active"
                          ? "border border-emerald-200 bg-emerald-50 text-emerald-700"
                          : agent.status === "idle"
                            ? "border border-amber-200 bg-amber-50 text-amber-700"
                            : "border border-gray-200 bg-gray-50 text-gray-600"
                      }`}
                    >
                      {agent.status}
                    </div>
                  </div>
                  <div className="mt-2">
                    <span className={`rounded-full border px-2 py-0.5 text-[11px] uppercase tracking-wide ${getRoleHeartbeatFreshness(agent.heartbeat_at, agent.status).tone}`}>
                      {getRoleHeartbeatFreshness(agent.heartbeat_at, agent.status).label}
                    </span>
                  </div>
                  <div className="mt-1 text-gray-500">{agent.agent}</div>
                  <div className="mt-2 text-gray-700">{agent.responsibility}</div>
                  <div className="mt-2 flex flex-wrap gap-2">
                    <span className="rounded-full border border-gray-200 bg-white px-2 py-1 text-[11px] text-gray-500">
                      Heartbeat: {agent.heartbeat_status ?? "offline"}
                    </span>
                    {agent.heartbeat_at ? (
                      <span className="rounded-full border border-gray-200 bg-white px-2 py-1 text-[11px] text-gray-500">
                        {new Date(agent.heartbeat_at).toLocaleTimeString()}
                      </span>
                    ) : null}
                  </div>
                  {agent.heartbeat_note ? (
                    <div className="mt-2 text-xs text-gray-500">{agent.heartbeat_note}</div>
                  ) : null}
                  <div className="mt-2 text-xs text-gray-500">
                    Talks to: {agent.talks_to.length > 0 ? agent.talks_to.join(" · ") : "none"}
                  </div>
                  <div className="mt-1 text-xs text-gray-500">
                    Receives from: {agent.receives_from.length > 0 ? agent.receives_from.join(" · ") : "none"}
                  </div>
                  <div className="mt-2 text-xs text-gray-500">
                    Messages: {agent.message_count}
                    {agent.last_message_at ? ` · Last seen ${new Date(agent.last_message_at).toLocaleString()}` : ""}
                  </div>
                  {Object.keys(agent.anchors).length > 0 ? (
                    <div className="mt-2 flex flex-wrap gap-2">
                      {Object.entries(agent.anchors).map(([key, value]) => (
                        <span key={`${agent.agent}-${key}`} className="rounded-full border border-gray-200 bg-white px-2 py-1 text-[11px] text-gray-500">
                          {key}={value}
                        </span>
                      ))}
                    </div>
                  ) : null}
                </div>
              ))}
            </div>
          </div>

          <div className="rounded-xl border p-4">
            <div className="text-sm font-medium text-gray-700">Analysis Links</div>
            {data.analysis_links.length === 0 ? (
              <div className="mt-2 text-sm text-gray-500">No analysis anchors linked yet.</div>
            ) : (
              <div className="mt-2 flex flex-wrap gap-2">
                {data.analysis_links.map((link) => (
                  <span key={link} className="rounded-full border border-gray-200 bg-gray-50 px-3 py-1 text-xs text-gray-600">
                    {link}
                  </span>
                ))}
              </div>
            )}
          </div>

          <div className="space-y-2">
            <div className="text-sm font-medium text-gray-700">Message Flow</div>
            <div className="rounded-xl border border-gray-200 bg-gray-50 p-3 text-xs text-gray-600">
              Architect decides, programmer executes, debugger verifies, analyst measures, forecaster predicts.
            </div>
            {data.messages.slice(0, 5).map((item) => (
              <div key={item.id} className="rounded-xl border p-3 text-sm text-gray-700">
                <div className="font-medium">
                  {item.source} → {item.target ?? "broadcast"} · {item.message_type}
                </div>
                <div className="mt-1 text-gray-500">{item.created_at}</div>
                {item.payload && typeof item.payload === "object" ? (
                  <div className="mt-2 flex flex-wrap gap-2 text-[11px] text-gray-500">
                    {Object.entries(item.payload)
                      .filter(([, value]) => typeof value === "string" || typeof value === "number")
                      .slice(0, 4)
                      .map(([key, value]) => (
                        <span key={`${item.id}-${key}`} className="rounded-full border border-gray-200 bg-gray-50 px-2 py-1">
                          {key}={String(value)}
                        </span>
                      ))}
                  </div>
                ) : null}
              </div>
            ))}
          </div>
        </div>
      )}
    </section>
  );
}
