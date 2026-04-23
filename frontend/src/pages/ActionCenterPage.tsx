import { useCallback, useEffect, useMemo, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { ControlDecisionCard, ControlPageFrame, ControlSection, ControlTimeline } from "../components/control";
import WorkflowGuide from "../components/shared/WorkflowGuide";
import type { ControlTimelineItem } from "../control/contracts";
import {
  approveAutonomyAction,
  executeAgentAction,
  getAgentDashboard,
  getAutonomyDashboard,
  getAutonomyHistory,
  getReportPreview,
  rejectAutonomyAction,
  requestAgentRollback,
  runAlertFlow,
  runAnalysis,
} from "../api/reports";
import { getIncident } from "../api/incidents";
import LearningFeedbackCard from "../components/reports/LearningFeedbackCard";
import ChapterCoachCard from "../components/shared/ChapterCoachCard";
import MemoryEvidenceCard from "../components/shared/MemoryEvidenceCard";
import LearningLoopRibbon from "../components/shared/LearningLoopRibbon";
import type {
  ActionCenterAnalysis,
  AgentExecutionResult,
  AgentRollbackResult,
  AgentDashboard,
  AutonomyDashboard,
  AutonomyHistory,
} from "../types/report";
import type { ReportLearningSummary } from "../types/report";
import type { IncidentDetailRead } from "../types/incident";
import { isAutonomyRuntimeEvent, useRuntimeEvents } from "../hooks/useRuntimeEvents";

export default function ActionCenterPage() {
  const [searchParams] = useSearchParams();
  const queryIncidentId = searchParams.get("incidentId");
  const queryAction = searchParams.get("action");
  const [autonomyDashboard, setAutonomyDashboard] = useState<AutonomyDashboard | null>(null);
  const [autonomyHistory, setAutonomyHistory] = useState<AutonomyHistory | null>(null);
  const [agentDashboard, setAgentDashboard] = useState<AgentDashboard | null>(null);
  const [incidentDetail, setIncidentDetail] = useState<IncidentDetailRead | null>(null);
  const [analysis, setAnalysis] = useState<ActionCenterAnalysis | null>(null);
  const [execution, setExecution] = useState<AgentExecutionResult | null>(null);
  const [rollback, setRollback] = useState<AgentRollbackResult | null>(null);
  const [learningSummary, setLearningSummary] = useState<ReportLearningSummary | null>(null);
  const [selectedAction, setSelectedAction] = useState<string | null>(queryAction);
  const [selectedIncidentId, setSelectedIncidentId] = useState<string | null>(queryIncidentId);
  const [analysisText, setAnalysisText] = useState("Webhook alert received. Check the incident path and recommend the safest action.");
  const [approvalNote, setApprovalNote] = useState("Approved via action center.");
  const [liveEvent, setLiveEvent] = useState<string | null>(null);
  const [liveAlert, setLiveAlert] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [running, setRunning] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const refreshAll = useCallback(async () => {
    const [dashboard, history, agents] = await Promise.all([
      getAutonomyDashboard(),
      getAutonomyHistory(),
      getAgentDashboard(),
    ]);
    setAutonomyDashboard(dashboard);
    setAutonomyHistory(history);
    setAgentDashboard(agents);
    setSelectedAction((current) => current ?? dashboard.decisions[0]?.action ?? null);
  }, []);

  useEffect(() => {
    if (queryIncidentId) setSelectedIncidentId(queryIncidentId);
    if (queryAction) setSelectedAction(queryAction);
  }, [queryIncidentId, queryAction]);

  useEffect(() => {
    async function loadIncident() {
      if (!selectedIncidentId) {
        setIncidentDetail(null);
        return;
      }
      try {
        const detail = await getIncident(selectedIncidentId);
        setIncidentDetail(detail as IncidentDetailRead);
      } catch {
        setIncidentDetail(null);
      }
    }

    void loadIncident();
  }, [selectedIncidentId]);

  useEffect(() => {
    async function load() {
      try {
        setLoading(true);
        await refreshAll();
        try {
          const reportPreview = await getReportPreview("7d");
          setLearningSummary(reportPreview.learning_summary);
        } catch {
          setLearningSummary(null);
        }
        setError(null);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Failed to load action center");
      } finally {
        setLoading(false);
      }
    }

    void load();
  }, []);

  useRuntimeEvents(
    useCallback(
      (event) => {
        if (!isAutonomyRuntimeEvent(event.event_type)) return;
        const eventLabel = event.event_type ?? "runtime event";
        setLiveEvent(eventLabel);
        setLiveAlert(`Live update received: ${eventLabel}`);
        void refreshAll().catch((err) => {
          setError(err instanceof Error ? err.message : "Failed to refresh action center");
        });
      },
      [refreshAll],
    ),
  );

  useEffect(() => {
    if (!liveAlert) return;
    const timer = window.setTimeout(() => setLiveAlert(null), 3500);
    return () => window.clearTimeout(timer);
  }, [liveAlert]);

  const learningLoopNote = learningSummary
    ? `Today Action Center learned to favor moves that have worked before and avoid the ones that did not.`
    : null;

  const analysisRequest = useMemo(() => {
    const context = autonomyDashboard?.context;
    return {
      analysis_id: analysis?.analysis_id ?? null,
      incident_id: selectedIncidentId ?? null,
      scenario_id: null,
      workspace_id: null,
      workflow_id: null,
      zone: context?.zone ?? "STABLE",
      pressure: context?.pressure ?? null,
      chaos_score: context?.chaos_score ?? null,
      instability: context?.instability ?? null,
      cmdb_context: incidentDetail?.cmdb_context ?? context?.cmdb_context ?? null,
      signals: context?.signals ?? [],
      summary: context?.summary ?? null,
      text: analysisText,
      trace_context: {
        ticketing_context: incidentDetail?.ticketing_context ?? null,
        cmdb_context: incidentDetail?.cmdb_context ?? context?.cmdb_context ?? null,
        observability_context: context?.observability_context ?? null,
      },
    };
  }, [analysis?.analysis_id, analysisText, autonomyDashboard?.context, incidentDetail, selectedIncidentId]);
  const businessImpact = useMemo(() => {
    const selected = autonomyDashboard?.decisions.find((item) => item.action === selectedAction) ?? autonomyDashboard?.decisions[0];
    const risk = selected?.risk ?? "low";
    const score = Number(selected?.score ?? 0);
    const cmdbContext = incidentDetail?.cmdb_context ?? null;
    return {
      businessValue:
        risk === "high"
          ? "Approving the right action can protect customer experience and stop the incident from creating more support load."
          : risk === "medium"
            ? "The main upside is reducing the amount of manual work needed to keep the situation stable."
            : "This action is mostly about preventing future noise and keeping the response focused.",
      safeAlternatives:
        risk === "high"
          ? "Simulate first, then approve only if the evidence still supports it."
          : "You can still simulate first if you want a lower-risk review path.",
      whyThisMatters:
        score >= 0.7
          ? "The action looks strong enough to matter, so it is worth checking whether it truly lowers blast radius."
          : "The action may help, but the value comes from confirming it lowers impact without introducing extra risk.",
      humanApprovalRequired: risk !== "low" || Boolean(autonomyDashboard?.pending_approvals.length),
      cmdbSource: String(cmdbContext?.source ?? "local"),
      ownerTeam: String(cmdbContext?.owner_team ?? "unassigned"),
      criticality: String(cmdbContext?.criticality ?? "n/a"),
      blastRadius: String(cmdbContext?.blast_radius ?? "n/a"),
    };
  }, [autonomyDashboard?.decisions, autonomyDashboard?.pending_approvals.length, incidentDetail, selectedAction]);

  async function handleRunAnalysis() {
    try {
      setRunning(true);
      const result = await runAnalysis(analysisRequest);
      setAnalysis(result);
      setSelectedAction(result.selected_action ?? result.dashboard.decisions[0]?.action ?? null);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to run analysis");
    } finally {
      setRunning(false);
    }
  }

  async function handleRunFlow() {
    try {
      setRunning(true);
      const result = await runAlertFlow({
        ...analysisRequest,
        action: selectedAction,
        approved: true,
        actor: "action-center",
        note: approvalNote,
        notify_slack: true,
      });
      setAnalysis(result.analysis);
      setExecution(result.execution ?? null);
      setSelectedAction(result.execution?.action ?? result.analysis.selected_action ?? selectedAction);
      await refreshAll();
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to run action flow");
    } finally {
      setRunning(false);
    }
  }

  async function handleExecute() {
    if (!selectedAction) return;
    try {
      setRunning(true);
      const result = await executeAgentAction({
        action: selectedAction,
        analysis_id: analysis?.analysis_id ?? null,
        advisory_id: analysis?.selected_action ?? selectedAction,
        incident_id: analysisRequest.incident_id,
        approved: true,
        actor: "action-center",
        note: approvalNote,
        context: {
          ...analysisRequest,
          selected_action: selectedAction,
        },
        notify_slack: true,
      });
      setExecution(result);
      await refreshAll();
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to execute agent action");
    } finally {
      setRunning(false);
    }
  }

  async function handleRollback() {
    if (!execution) return;
    try {
      setRunning(true);
      const result = await requestAgentRollback({
        action_id: execution.action_id,
        execution_id: execution.execution_id,
        action: execution.action,
        analysis_id: execution.analysis_id ?? null,
        advisory_id: execution.advisory_id ?? null,
        incident_id: execution.incident_id ?? null,
        actor: "action-center",
        reason: "Operator requested rollback from action center",
        context: execution.result ?? {},
        notify_slack: true,
      });
      setRollback(result);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to request rollback");
    } finally {
      setRunning(false);
    }
  }

  async function handleApprove(id: string) {
    try {
      setRunning(true);
      await approveAutonomyAction(id, approvalNote);
      await refreshAll();
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to approve action");
    } finally {
      setRunning(false);
    }
  }

  async function handleReject(id: string) {
    try {
      setRunning(true);
      await rejectAutonomyAction(id, "Rejected in Action Center");
      await refreshAll();
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to reject action");
    } finally {
      setRunning(false);
    }
  }

  if (loading) return <div className="p-6">Loading Action Center...</div>;
  if (error) return <div className="p-6 text-red-600">Failed to load Action Center: {error}</div>;
  if (!autonomyDashboard || !autonomyHistory || !agentDashboard) return <div className="p-6">No action center data available.</div>;

  const decisionTimeline: ControlTimelineItem[] = autonomyDashboard.decisions.slice(0, 6).map(
    (decision, index): ControlTimelineItem => ({
      id: `decision-${index}-${decision.action}`,
      title: decision.label,
      detail: `${decision.status} · score ${Number(decision.score ?? 0).toFixed(2)} · risk ${decision.risk} · rollback ${decision.rollback_capable ? "yes" : "no"}`,
      tone: decision.status === "approved" ? "stable" : decision.status === "requires_approval" ? "warning" : "neutral",
    }),
  );

  const executionTimeline: ControlTimelineItem[] = [
    ...(analysis?.dashboard.executed ?? []).map(
      (event): ControlTimelineItem => ({
        id: `exec-${event.id}`,
        title: event.action,
        detail: `${event.result_state} · ${event.actor ?? "system"} · ${new Date(event.created_at).toLocaleString()}`,
        tone: event.result_state === "executed" ? "stable" : "warning",
      }),
    ),
    ...(autonomyHistory.events ?? []).slice(0, 4).map(
      (event): ControlTimelineItem => ({
        id: `history-${event.id}`,
        title: event.action,
        detail: `${event.result_state} · ${event.risk}`,
        tone: event.result_state === "executed" ? "stable" : "warning",
      }),
    ),
  ];

  const selectedDecision = analysis?.dashboard.decisions.find((item) => item.action === selectedAction) ?? null;
  const selectedRollbackCapable = selectedDecision?.rollback_capable ?? false;

  return (
    <ControlPageFrame
      title="Action Center"
      subtitle="Analysis -> advisory -> execute -> verify -> rollback request."
      stateLabel={analysis?.selected_action ?? selectedAction ?? "No action selected"}
      stateTone="stable"
      kpis={[
        { label: "Pending approvals", value: autonomyDashboard.pending_approvals.length },
        { label: "Executed", value: autonomyDashboard.executed.length },
        { label: "Blocked", value: autonomyDashboard.blocked.length },
        { label: "Agents active", value: agentDashboard.active_agent_count },
      ]}
    >
      <LearningLoopRibbon note={learningLoopNote} />

      <div className="rounded-2xl border border-[var(--border)] bg-[var(--surface-soft)] p-3 text-sm text-[var(--text-muted)]">
        Start with the analysis prompt, then select or approve the safest action before you execute anything.
      </div>
      <div className="rounded-2xl border border-dashed border-slate-300 bg-slate-50 p-3 text-sm text-slate-700">
        <div className="font-semibold text-slate-900">Agent lifecycle in this page</div>
        <pre className="mt-2 whitespace-pre-wrap font-mono text-xs leading-6 text-slate-600">{`signal / tick
  -> ObservabilityAgent
  -> DiagnosisAgent
  -> ForecastAgent
  -> DecisionAgent
  -> ExecutionAgent
  -> outcome / memory / audit trail`}</pre>
        <div className="mt-2 text-xs text-slate-600">
          Action Center sits at the decision and execution step. It is where the system turns analysis into a chosen action, then records the
          result for audit and learning.
        </div>
      </div>
      <ControlSection title="CMDB context used by Action Center" subtitle="This is the ownership layer the approval step should respect.">
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-4">
          <div className="rounded-2xl border bg-white p-4">
            <div className="text-sm text-slate-500">Source</div>
            <div className="mt-1 text-lg font-semibold">{businessImpact.cmdbSource}</div>
          </div>
          <div className="rounded-2xl border bg-white p-4">
            <div className="text-sm text-slate-500">Owner team</div>
            <div className="mt-1 text-lg font-semibold">{businessImpact.ownerTeam}</div>
          </div>
          <div className="rounded-2xl border bg-white p-4">
            <div className="text-sm text-slate-500">Criticality</div>
            <div className="mt-1 text-lg font-semibold">{businessImpact.criticality}</div>
          </div>
          <div className="rounded-2xl border bg-white p-4">
            <div className="text-sm text-slate-500">Blast radius</div>
            <div className="mt-1 text-lg font-semibold">{businessImpact.blastRadius}</div>
          </div>
        </div>
      </ControlSection>

      <WorkflowGuide
        title="How to use Action Center"
        intro="Use this page when you want to approve, execute, or roll back a response."
        steps={[
          { title: "Read the analysis", detail: "Review the recommended action and the operational context before you act." },
          { title: "Choose a response", detail: "Approve, execute, or keep the action pending based on the risk and evidence." },
          { title: "Verify the result", detail: "Check the execution timeline, the live update banner, and rollback options." },
        ]}
        links={[
          { label: "Open Incident Analysis", to: "/incident-analysis" },
          { label: "Open Forecasting", to: "/forecasting" },
          { label: "Open Reports", to: "/reporting" },
        ]}
        footer="This is the execution surface. Use it after you have enough evidence to move from analysis to action."
      />

      {liveAlert && (
        <div className="rounded-2xl border border-emerald-300 bg-emerald-50 px-4 py-3 text-sm text-emerald-900">
          {liveAlert}
        </div>
      )}

      <div className="rounded-2xl border border-dashed border-slate-300 bg-slate-50 px-4 py-2 text-xs uppercase tracking-wide text-slate-500">
        Live updates: {liveEvent ?? "waiting for /runtime/events/ws"}
      </div>

      <ControlSection title="Workflow Inputs" subtitle="Seed the analysis with the current trust-layer context.">
        <ChapterCoachCard
          title="How to prepare an action review"
          example="The incident summary points to a restart, so you check whether that step would actually reduce blast radius before approving it for customers."
          mistake="Approving a risky action before checking the evidence and the rollback path."
          nextStep="If the action looks safe, approve it; if not, keep it pending and inspect the advisory first."
        />
        <div className="grid grid-cols-1 gap-4 xl:grid-cols-2">
          <div className="rounded-2xl border bg-white p-4">
            <div className="text-sm font-medium text-slate-700">Analysis Prompt</div>
            <textarea
              value={analysisText}
              onChange={(event) => setAnalysisText(event.target.value)}
              rows={5}
              className="mt-3 w-full rounded-xl border border-slate-200 p-3 text-sm outline-none focus:border-slate-900"
            />
            <div className="mt-3 flex flex-wrap gap-3">
              <button
                type="button"
                disabled={running}
                onClick={handleRunAnalysis}
                className="rounded-xl border border-slate-900 bg-slate-900 px-4 py-2 text-sm font-medium text-white disabled:opacity-60"
              >
                Run Analysis
              </button>
              <button
                type="button"
                disabled={running}
                onClick={handleRunFlow}
                className="rounded-xl border border-slate-200 bg-white px-4 py-2 text-sm font-medium text-slate-700 disabled:opacity-60"
              >
                Run Full Flow
              </button>
            </div>
          </div>

          <div className="rounded-2xl border bg-white p-4">
            <div className="text-sm font-medium text-slate-700">Approval Note</div>
            <input
              value={approvalNote}
              onChange={(event) => setApprovalNote(event.target.value)}
              className="mt-3 w-full rounded-xl border border-slate-200 p-3 text-sm outline-none focus:border-slate-900"
            />
            <div className="mt-3 text-sm text-slate-600">
              Selected action: <span className="font-medium text-slate-900">{selectedAction ?? "none"}</span>
            </div>
            <div className="mt-2 text-sm text-slate-600">
              Rollback capable:{" "}
              <span className="font-medium text-slate-900">
                {selectedRollbackCapable ? "yes" : "no"}
              </span>
            </div>
            <div className="mt-3 flex flex-wrap gap-3">
              <button
                type="button"
                disabled={running || !selectedAction}
                onClick={handleExecute}
                className="rounded-xl border border-emerald-700 bg-emerald-700 px-4 py-2 text-sm font-medium text-white disabled:opacity-60"
              >
                Execute Selected Action
              </button>
              <button
                type="button"
                disabled={running || !execution || !selectedRollbackCapable}
                onClick={handleRollback}
                className="rounded-xl border border-amber-200 bg-amber-50 px-4 py-2 text-sm font-medium text-amber-800 disabled:opacity-60"
              >
                {selectedRollbackCapable ? "Request Rollback" : "Rollback Not Supported"}
              </button>
            </div>
          </div>
        </div>
      </ControlSection>

      {analysis ? (
        <MemoryEvidenceCard
          memories={analysis.dashboard.context.retrieved_memories}
          subtitle="Action Center uses similar cases before it recommends an execution path."
          emptyText="Run analysis to see which previous cases informed the current action recommendation."
        />
      ) : null}

      <ControlSection title="Advisory Actions List" subtitle="The analysis output that feeds execution.">
        <div className="grid grid-cols-1 gap-4 xl:grid-cols-2">
          {analysis?.dashboard.decisions.length ? (
            analysis.dashboard.decisions.slice(0, 6).map((decision) => (
              <ControlDecisionCard
                key={decision.action}
                title={decision.label}
                why={[decision.reason, `Policy ${String(decision.policy_result)}`, `Rollback ${decision.rollback_capable ? "supported" : "not supported"}`]}
                impact={[`Rank ${decision.rank ?? 0}`, `Score ${Number(decision.score ?? 0).toFixed(2)}`]}
                confidence={Math.max(50, Math.round((decision.score ?? 0) * 100))}
                risk={decision.risk}
                consequence={decision.status}
                actions={[
                  { label: "Select", tone: "primary", onClick: () => setSelectedAction(decision.action) },
                ]}
              />
            ))
          ) : (
            <div className="rounded-2xl border p-4 text-sm text-slate-500">Run analysis to generate advisory actions.</div>
          )}
        </div>
      </ControlSection>

      <ControlSection title="Business Impact" subtitle="What this action means for customer pain, team effort, and approval discipline.">
        <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
          <div className="rounded-2xl border bg-white p-4">
            <div className="text-sm text-slate-500">Business value</div>
            <div className="mt-1 text-base font-semibold">{businessImpact.businessValue}</div>
          </div>
          <div className="rounded-2xl border bg-white p-4">
            <div className="text-sm text-slate-500">Safe alternatives</div>
            <div className="mt-1 text-base font-semibold">{businessImpact.safeAlternatives}</div>
          </div>
          <div className="rounded-2xl border bg-white p-4">
            <div className="text-sm text-slate-500">Human approval</div>
            <div className="mt-1 text-base font-semibold">{businessImpact.humanApprovalRequired ? "Required" : "Not required"}</div>
            <div className="mt-2 text-sm text-slate-600">{businessImpact.whyThisMatters}</div>
          </div>
        </div>
      </ControlSection>

      {learningSummary ? <LearningFeedbackCard data={learningSummary} /> : null}

      <ControlSection title="Approval Panel" subtitle="Approve or reject pending actions before execution.">
        <div className="space-y-3">
          {autonomyDashboard.pending_approvals.length === 0 ? (
            <div className="rounded-2xl border p-4 text-sm text-slate-500">No pending approvals.</div>
          ) : (
            autonomyDashboard.pending_approvals.map((approval) => (
              <div key={approval.id} className="rounded-2xl border border-slate-200 bg-white p-4">
                <div className="flex flex-wrap items-center justify-between gap-3">
                  <div>
                    <div className="font-medium text-slate-800">{approval.action}</div>
                    <div className="text-xs text-slate-500">{approval.reason}</div>
                  </div>
                  <div className="flex flex-wrap gap-2">
                    <button
                      type="button"
                      onClick={() => handleApprove(approval.id)}
                      className="rounded-xl border border-emerald-200 bg-emerald-50 px-3 py-1.5 text-sm font-medium text-emerald-700"
                    >
                      Approve
                    </button>
                    <button
                      type="button"
                      onClick={() => handleReject(approval.id)}
                      className="rounded-xl border border-rose-200 bg-rose-50 px-3 py-1.5 text-sm font-medium text-rose-700"
                    >
                      Reject
                    </button>
                  </div>
                </div>
                <div className="mt-2 text-xs text-slate-500">
                  Risk {approval.risk} · Status {approval.status} · Created {new Date(approval.created_at).toLocaleString()}
                </div>
              </div>
            ))
          )}
        </div>
      </ControlSection>

      <ControlSection title="Execution Logs" subtitle="What the agent did and how notifications were dispatched.">
        <div className="grid grid-cols-1 gap-4 xl:grid-cols-2">
          <div className="rounded-2xl border bg-white p-4">
            <div className="text-sm font-medium text-slate-700">Latest Execution</div>
            {execution ? (
              <div className="mt-3 space-y-2 text-sm text-slate-600">
                <div>Action: {execution.action}</div>
                <div>Status: {execution.status}</div>
                <div>Verified: {String(execution.verification?.verified ?? false)}</div>
                <div>Verification note: {String(execution.verification?.reason ?? "n/a")}</div>
                <div>Action ID: {execution.action_id}</div>
                <div>Execution ID: {execution.execution_id}</div>
                <div>Slack: {String(execution.slack_dispatch.status ?? "skipped")}</div>
              </div>
            ) : (
              <div className="mt-3 text-sm text-slate-500">No execution has been run yet.</div>
            )}
          </div>
          <div className="rounded-2xl border bg-white p-4">
            <div className="text-sm font-medium text-slate-700">Timeline</div>
            <ControlTimeline items={executionTimeline} />
          </div>
        </div>
      </ControlSection>

      <ControlSection title="Rollback Controls" subtitle="Safe rollback requests are logged and notified.">
        <div className="rounded-2xl border bg-white p-4 text-sm text-slate-600">
          {rollback ? (
            <div className="space-y-1">
              <div>Status: {rollback.status}</div>
              <div>Verified: {String(rollback.verification?.verified ?? false)}</div>
              <div>Verification note: {String(rollback.verification?.reason ?? "n/a")}</div>
              <div>Action ID: {rollback.action_id}</div>
              <div>Execution ID: {rollback.execution_id}</div>
              <div>Action: {rollback.action ?? "n/a"}</div>
              <div>Slack: {String(rollback.slack_dispatch.status ?? "skipped")}</div>
            </div>
          ) : (
            <div>No rollback requested yet.</div>
          )}
        </div>
      </ControlSection>

      <ControlSection title="Agent Status" subtitle="The live coordination state behind the action center.">
        <div className="grid grid-cols-1 gap-4 xl:grid-cols-3">
          <div className="rounded-2xl border bg-white p-4">
            <div className="text-sm text-slate-500">Active agents</div>
            <div className="mt-1 text-2xl font-semibold">{agentDashboard.active_agent_count}</div>
          </div>
          <div className="rounded-2xl border bg-white p-4">
            <div className="text-sm text-slate-500">Pending approvals</div>
            <div className="mt-1 text-2xl font-semibold">{autonomyDashboard.pending_approvals.length}</div>
          </div>
          <div className="rounded-2xl border bg-white p-4">
            <div className="text-sm text-slate-500">Executed actions</div>
            <div className="mt-1 text-2xl font-semibold">{autonomyDashboard.executed.length}</div>
          </div>
        </div>
      </ControlSection>
    </ControlPageFrame>
  );
}
