import { useEffect, useMemo, useState, type ChangeEvent } from "react";
import { Link, useNavigate, useSearchParams } from "react-router-dom";
import { ControlPageFrame, ControlSection } from "../components/control";
import IncidentSummaryCards from "../components/incidents/IncidentSummaryCards";
import IncidentDetailPanel from "../components/incidents/IncidentDetailPanel";
import IncidentSlaStatusSection from "../components/incidents/IncidentSlaStatusSection";
import IncidentBreachRiskCard from "../components/incidents/IncidentBreachRiskCard";
import IncidentCorrelationConfidenceSection from "../components/incidents/IncidentCorrelationConfidenceSection";
import IncidentRelatedServersSection from "../components/incidents/IncidentRelatedServersSection";
import IncidentRelatedApplicationsSection from "../components/incidents/IncidentRelatedApplicationsSection";
import IncidentRelatedEventsSection from "../components/incidents/IncidentRelatedEventsSection";
import LearningLoopRibbon from "../components/shared/LearningLoopRibbon";
import MemoryEvidenceCard from "../components/shared/MemoryEvidenceCard";
import ChapterCoachCard from "../components/shared/ChapterCoachCard";
import WorkflowGuide from "../components/shared/WorkflowGuide";
import { getObservabilityStatus } from "../api/analytics";
import { getIncident, listIncidents } from "../api/incidents";
import { getReportPreview, runAnalysis } from "../api/reports";
import LearningFeedbackCard from "../components/reports/LearningFeedbackCard";
import type { ObservabilityStatus } from "../types/analytics";
import type { IncidentDetailRead, IncidentRead } from "../types/incident";
import type { ActionCenterAnalysis, ReportLearningSummary } from "../types/report";

export default function IncidentAnalysisPage() {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const queryIncidentId = searchParams.get("incidentId");
  const [incidents, setIncidents] = useState<IncidentRead[]>([]);
  const [selectedIncidentIds, setSelectedIncidentIds] = useState<string[]>([]);
  const [detail, setDetail] = useState<IncidentDetailRead | null>(null);
  const [question, setQuestion] = useState("What is the safest next action for this ticket?");
  const [analysis, setAnalysis] = useState<ActionCenterAnalysis | null>(null);
  const [observability, setObservability] = useState<ObservabilityStatus | null>(null);
  const [learningSummary, setLearningSummary] = useState<ReportLearningSummary | null>(null);
  const [asking, setAsking] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function load() {
      try {
        setLoading(true);
        const rows = await listIncidents(20, 0);
        setIncidents(rows);
        try {
          setObservability(await getObservabilityStatus());
        } catch {
          setObservability(null);
        }
        try {
          const reportPreview = await getReportPreview("7d");
          setLearningSummary(reportPreview.learning_summary);
        } catch {
          setLearningSummary(null);
        }
        const initialId = queryIncidentId ?? rows[0]?.sys_id ?? null;
        let initialDetail: IncidentDetailRead | null = null;
        if (initialId) {
          try {
            initialDetail = await getIncident(initialId);
          } catch {
            initialDetail = null;
          }
        }
        const selectedId = initialDetail?.sys_id ?? rows[0]?.sys_id ?? null;
        setSelectedIncidentIds(selectedId ? [selectedId] : []);
        setDetail(initialDetail ?? (selectedId ? await getIncident(selectedId) : null));
        setAnalysis(null);
        setError(null);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Failed to load incident analysis");
      } finally {
        setLoading(false);
      }
    }

    void load();
  }, [queryIncidentId]);

  const learningLoopNote = learningSummary
    ? `Today this ticket view learned from the evidence in front of it, plus how similar actions and forecasts played out before.`
    : null;

  const selectedIncidentId = selectedIncidentIds[0] ?? detail?.sys_id ?? null;

  const quickLinks = useMemo(() => {
    if (!selectedIncidentId) return null;
    return {
      detail: `/incidents/${encodeURIComponent(selectedIncidentId)}`,
      actionCenter: `/action-center?incidentId=${encodeURIComponent(selectedIncidentId)}`,
      forecasting: `/forecasting?incidentId=${encodeURIComponent(selectedIncidentId)}`,
      analysisBuilder: `/analysis-builder?incidentId=${encodeURIComponent(selectedIncidentId)}`,
    };
  }, [selectedIncidentId]);

  const analysisNarrative = useMemo(() => {
    if (!analysis) return null;
    const summaryText = analysis.dashboard.summary.join(" ").trim();
    const selectedAction = analysis.selected_action ?? "no specific action";
    const openIncidents = analysis.dashboard.context.total_open_incidents;
    const pressure = analysis.dashboard.context.pressure;
    const chaosScore = analysis.dashboard.context.chaos_score;
    const pendingApprovals = analysis.dashboard.pending_approvals.length;

    const pressurePhrase =
      chaosScore <= 0.15
        ? "the system looks fairly calm"
        : chaosScore <= 0.4
          ? "the system is showing early strain"
          : chaosScore <= 0.7
            ? "the system is under noticeable pressure"
            : "the system is under heavy pressure";

    const approvalPhrase =
      pendingApprovals === 0
        ? "there are no approvals waiting"
        : pendingApprovals === 1
          ? "one approval still needs attention"
          : `${pendingApprovals} approvals are still waiting`;

    const loadPhrase =
      openIncidents <= 10
        ? "the incident load is relatively low"
        : openIncidents <= 100
          ? "there is a moderate amount of incident activity"
          : "there is a large incident backlog";

    return {
      summaryText,
      selectedAction,
      loadPhrase,
      pressurePhrase,
      approvalPhrase,
      openIncidents,
      pressure,
      chaosScore,
      pendingApprovals,
    };
  }, [analysis]);

  const dependencyNarrative = useMemo(() => {
    if (!detail) return null;
    const serverCount = detail.related_servers.length;
    const appCount = detail.related_applications.length;
    const eventCount = detail.related_events.length;
    const totalLinked = serverCount + appCount + eventCount;
    const priority = detail.priority ?? 0;
    const slaStatus = detail.sla?.status ?? "unknown";

    const riskPhrase =
      priority <= 1
        ? "this is a high-priority ticket and the dependency chain is likely to be noisy"
        : priority === 2
          ? "this ticket is important enough that its dependencies deserve close attention"
          : "this ticket looks less urgent, but the dependency chain can still show where the issue spreads";

    const ifSolved =
      totalLinked === 0
        ? "If you resolve it, the ticket should close cleanly, but there are no linked dependencies to prove that the pressure has moved anywhere else."
        : `If you resolve it, the ${serverCount} server${serverCount === 1 ? "" : "s"}, ${appCount} application${appCount === 1 ? "" : "s"}, and ${eventCount} event${eventCount === 1 ? "" : "s"} linked to this ticket should quiet down first, which usually reduces follow-on alerts.`;

    const ifNotSolved =
      totalLinked === 0
        ? "If you leave it open, the main risk is continued manual noise and slower response, even though the dependency map is empty."
        : `If you leave it open, the same dependency chain can keep spreading pressure across the related servers and applications, especially if the SLA is ${slaStatus}.`;

    const crossServer =
      serverCount > 1
        ? `You already have ${serverCount} servers attached to this ticket, so it is a good candidate for cross-server influence analysis.`
        : serverCount === 1
          ? "There is one direct server link, so use the topology graph to see whether the issue is shared with nearby services."
          : "No direct server link is attached yet, so the topology graph and events stream are the best place to look for the hidden dependency path.";

    return { riskPhrase, ifSolved, ifNotSolved, crossServer };
  }, [detail]);

  async function handlePrimarySelect(id: string) {
    try {
      setSelectedIncidentIds([id]);
      setDetail(await getIncident(id));
      setAnalysis(null);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load incident detail");
    }
  }

  async function handleSelectFromDropdown(event: ChangeEvent<HTMLSelectElement>) {
    const ids = Array.from(event.target.selectedOptions).map((option) => option.value);
    const nextIds = ids.length > 0 ? ids : selectedIncidentIds.slice(0, 1);
    setSelectedIncidentIds(nextIds);

    const primaryId = nextIds[0];
    if (!primaryId) return;

    try {
      setDetail(await getIncident(primaryId));
      setAnalysis(null);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load incident detail");
    }
  }

  function handleToggleIncident(id: string) {
    setSelectedIncidentIds((current) => {
      if (current.includes(id)) {
        const next = current.filter((item) => item !== id);
        return next.length > 0 ? next : [id];
      }
      return [id, ...current];
    });
    if (selectedIncidentIds[0] !== id) void handlePrimarySelect(id);
  }

  async function handleAsk() {
    if (!detail || !selectedIncidentId) return;
    try {
      setAsking(true);
      const result = await runAnalysis({
        incident_id: selectedIncidentId,
        analysis_id: null,
        scenario_id: null,
        workspace_id: null,
        workflow_id: null,
        zone: detail.execution_context?.environment ?? "incident-analysis",
        pressure: detail.priority ?? null,
        chaos_score: detail.breach_risk?.score ?? null,
        instability: detail.priority ? Math.max(0, 5 - detail.priority) : null,
        signals: [
          detail.short_description ?? "",
          detail.ticketing_context?.summary ?? "",
          detail.ticketing_context?.business_effect ?? "",
          observability?.observability_context?.summary ?? "",
          observability?.observability_context?.business_effect ?? "",
          ...(detail.ticketing_context?.history?.slice(0, 3).flatMap((entry) => (entry.note ? [entry.note] : [])) ?? []),
          ...(detail.related_events.slice(0, 5).map((event) => event.message ?? "").filter(Boolean)),
        ].filter(Boolean),
        summary: detail.short_description ?? detail.description ?? null,
        text: question.trim(),
        trace_context: {
          ticketing_context: detail.ticketing_context,
          cmdb_context: detail.cmdb_context,
          observability_context: observability?.observability_context,
        },
      });
      setAnalysis(result);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to run natural language analysis");
    } finally {
      setAsking(false);
    }
  }

  if (loading) return <div className="p-6">Loading incident analysis...</div>;
  if (error) return <div className="p-6 text-red-600">Failed to load incident analysis: {error}</div>;
  if (incidents.length === 0) {
    return (
      <div className="p-6">
        <div className="rounded-2xl border border-[var(--border)] bg-white p-5 shadow-sm">
          <div className="text-lg font-semibold text-[var(--text)]">No incident data available</div>
          <div className="mt-2 text-sm text-[var(--text-muted)]">
            The incident API returned no rows, so there is nothing to select yet.
          </div>
          <div className="mt-3 text-sm text-[var(--text-muted)]">
            Run <code className="rounded bg-[var(--surface-soft)] px-1 py-0.5">bash scripts/bootstrap_analysis.sh</code> to
            seed the database only when it is empty. If tickets already exist, the script skips them.
          </div>
        </div>
      </div>
    );
  }

  return (
    <ControlPageFrame
      title="Incident Analysis"
      subtitle="Why is this happening?"
      stateLabel={selectedIncidentId && detail ? detail.priority?.toString() ?? "Investigate" : "Investigate"}
      stateTone="watch"
      kpis={[
        { label: "Open incidents", value: incidents.length },
        { label: "Selected priority", value: detail?.priority ?? "N/A" },
        { label: "Related servers", value: detail?.related_servers.length ?? 0 },
        { label: "Related apps", value: detail?.related_applications.length ?? 0 },
      ]}
    >
      <LearningLoopRibbon note={learningLoopNote} />

      <div className="rounded-2xl border border-[var(--border)] bg-[var(--surface-soft)] p-3 text-sm text-[var(--text-muted)]">
        Start by selecting a ticket, then read the evidence and ask a question to decide whether to investigate, simulate, or remediate.
      </div>

      <WorkflowGuide
        title="How to use Incident Analysis"
        intro="Start here when you want to pick a ticket and decide what to do with it."
        steps={[
          { title: "Select a ticket", detail: "Use the dropdown or the ticket cards to choose one or more incidents from the queue." },
          { title: "Read the evidence", detail: "Inspect related servers, applications, events, SLA state, and correlation confidence." },
          { title: "Choose a next step", detail: "Open Action Center, Forecasting, or Analysis Builder depending on whether you want to act, simulate, or investigate." },
        ]}
        links={[
          { label: "Open Incidents", to: "/incidents" },
          { label: "Open Action Center", to: "/action-center" },
          { label: "Open Forecasting", to: "/forecasting" },
          { label: "Open Analysis Builder", to: "/analysis-builder" },
          { label: "Open Guide", to: "/guide" },
        ]}
        footer="This page is the best place to start when you already know you want to work one ticket end to end."
      />

      <ControlSection title="What these values mean" subtitle="Each number tells you something about urgency, workload, and how much evidence the system has.">
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-4">
          <div className="rounded-2xl border border-[var(--border)] bg-white p-4">
            <div className="text-sm font-semibold text-[var(--text)]">Open incidents</div>
            <div className="mt-2 text-2xl font-semibold text-[var(--ink)]">{incidents.length}</div>
            <div className="mt-2 text-sm text-[var(--text-muted)]">
              This is the size of the current queue. A larger number means the platform has more work in flight, so you should expect
              more context and usually a more cautious next step.
            </div>
          </div>
          <div className="rounded-2xl border border-[var(--border)] bg-white p-4">
            <div className="text-sm font-semibold text-[var(--text)]">Selected priority</div>
            <div className="mt-2 text-2xl font-semibold text-[var(--ink)]">{detail?.priority ?? "N/A"}</div>
            <div className="mt-2 text-sm text-[var(--text-muted)]">
              Lower numbers are usually more urgent. In practice, a P1 or P2 ticket deserves faster attention than a lower-priority
              ticket, because the business impact is usually higher.
            </div>
          </div>
          <div className="rounded-2xl border border-[var(--border)] bg-white p-4">
            <div className="text-sm font-semibold text-[var(--text)]">Related servers</div>
            <div className="mt-2 text-2xl font-semibold text-[var(--ink)]">{detail?.related_servers.length ?? 0}</div>
            <div className="mt-2 text-sm text-[var(--text-muted)]">
              These are the infrastructure dependencies linked to the ticket. More related servers means a wider blast radius and more
              places to check when you are looking for the root cause.
            </div>
          </div>
          <div className="rounded-2xl border border-[var(--border)] bg-white p-4">
            <div className="text-sm font-semibold text-[var(--text)]">Related applications</div>
            <div className="mt-2 text-2xl font-semibold text-[var(--ink)]">{detail?.related_applications.length ?? 0}</div>
            <div className="mt-2 text-sm text-[var(--text-muted)]">
              These are the application dependencies around the ticket. If several apps are involved, the issue is more likely to be
              shared across services instead of isolated to one component.
            </div>
          </div>
          <div className="rounded-2xl border border-[var(--border)] bg-white p-4">
            <div className="text-sm font-semibold text-[var(--text)]">SLA state</div>
            <div className="mt-2 text-2xl font-semibold text-[var(--ink)]">{detail?.sla?.status ?? "N/A"}</div>
            <div className="mt-2 text-sm text-[var(--text-muted)]">
              The SLA tells you whether time is still on your side. If it is open or nearing breach, the practical effect is that the
              ticket needs faster action or tighter monitoring.
            </div>
          </div>
          <div className="rounded-2xl border border-[var(--border)] bg-white p-4">
            <div className="text-sm font-semibold text-[var(--text)]">Breach risk</div>
            <div className="mt-2 text-2xl font-semibold text-[var(--ink)]">{detail?.breach_risk?.label ?? "N/A"}</div>
            <div className="mt-2 text-sm text-[var(--text-muted)]">
              Breach risk combines time and pressure into a simple warning. Higher risk means delay is more expensive and the system is
              more likely to keep hurting until someone acts.
            </div>
          </div>
          <div className="rounded-2xl border border-[var(--border)] bg-white p-4">
            <div className="text-sm font-semibold text-[var(--text)]">Correlation confidence</div>
            <div className="mt-2 text-2xl font-semibold text-[var(--ink)]">{detail?.correlation_confidence.length ?? 0}</div>
            <div className="mt-2 text-sm text-[var(--text-muted)]">
              This is how much evidence exists between the ticket and the events behind it. More confidence means the system has a
              clearer explanation for why the ticket is linked to the incident pattern.
            </div>
          </div>
        </div>
        <div className="mt-4 rounded-2xl border border-[var(--border)] bg-[var(--surface-soft)] p-4 text-sm text-[var(--text-muted)]">
          The practical effect is simple: combine ticket load, priority, related systems, and correlation confidence to decide whether
          the safer move is to investigate more, simulate the fix, or send the ticket straight to Action Center.
        </div>
      </ControlSection>

      <ControlSection title="CMDB context" subtitle="This is the ownership and dependency layer the agents use to understand business impact.">
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-4">
          <div className="rounded-2xl border border-[var(--border)] bg-white p-4">
            <div className="text-sm font-semibold text-[var(--text)]">Owner team</div>
            <div className="mt-2 text-xl font-semibold text-[var(--ink)]">{detail?.cmdb_context?.owner_team ?? "N/A"}</div>
            <div className="mt-2 text-sm text-[var(--text-muted)]">
              This is the team the system believes should own the dependency path. It is the first place to go when you need a human
              decision or operational follow-up.
            </div>
          </div>
          <div className="rounded-2xl border border-[var(--border)] bg-white p-4">
            <div className="text-sm font-semibold text-[var(--text)]">Criticality</div>
            <div className="mt-2 text-xl font-semibold text-[var(--ink)]">{detail?.cmdb_context?.criticality ?? "N/A"}</div>
            <div className="mt-2 text-sm text-[var(--text-muted)]">
              Criticality tells you how important the ticket path is. Higher criticality means the issue is more likely to affect
              customers or multiple linked services.
            </div>
          </div>
          <div className="rounded-2xl border border-[var(--border)] bg-white p-4">
            <div className="text-sm font-semibold text-[var(--text)]">Customer-facing</div>
            <div className="mt-2 text-xl font-semibold text-[var(--ink)]">
              {detail?.cmdb_context?.customer_facing ? "Yes" : "No"}
            </div>
            <div className="mt-2 text-sm text-[var(--text-muted)]">
              If this is customer-facing, the same incident is more likely to affect external users and create business pressure sooner.
            </div>
          </div>
          <div className="rounded-2xl border border-[var(--border)] bg-white p-4">
            <div className="text-sm font-semibold text-[var(--text)]">Blast radius</div>
            <div className="mt-2 text-xl font-semibold text-[var(--ink)]">{detail?.cmdb_context?.blast_radius ?? "N/A"}</div>
            <div className="mt-2 text-sm text-[var(--text-muted)]">
              This describes how far the issue is likely to spread if nobody intervenes. Wider blast radius usually means more support
              work and more operational risk.
            </div>
          </div>
        </div>
        <div className="mt-4 rounded-2xl border border-[var(--border)] bg-[var(--surface-soft)] p-4 text-sm text-[var(--text-muted)]">
          {detail?.cmdb_context?.business_effect ??
            "The CMDB context connects the ticket to ownership and dependencies so the agents can explain the business effect in plain language."}
        </div>
      </ControlSection>

      <ControlSection title="Live observability" subtitle="This is the live signal layer the agents use to reason about current pressure and instability.">
        {observability ? (
          <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-4">
            <div className="rounded-2xl border border-[var(--border)] bg-white p-4">
              <div className="text-sm font-semibold text-[var(--text)]">Source</div>
              <div className="mt-2 text-xl font-semibold text-[var(--ink)]">
                {observability.observability_context?.source_system ?? observability.observability_context?.source ?? "local"}
              </div>
              <div className="mt-2 text-sm text-[var(--text-muted)]">
                {observability.observability_context?.available ? "Live metrics are available." : "Live metrics are unavailable, so local signals are doing the work."}
              </div>
            </div>
            <div className="rounded-2xl border border-[var(--border)] bg-white p-4">
              <div className="text-sm font-semibold text-[var(--text)]">Latest pressure</div>
              <div className="mt-2 text-xl font-semibold text-[var(--ink)]">{observability.latest_pressure.toFixed(2)}</div>
              <div className="mt-2 text-sm text-[var(--text-muted)]">
                This is the freshest pressure signal feeding the agents.
              </div>
            </div>
            <div className="rounded-2xl border border-[var(--border)] bg-white p-4">
              <div className="text-sm font-semibold text-[var(--text)]">Live chaos</div>
              <div className="mt-2 text-xl font-semibold text-[var(--ink)]">{observability.live_chaos?.toFixed(2) ?? observability.chaos.toFixed(2)}</div>
              <div className="mt-2 text-sm text-[var(--text-muted)]">
                The agents combine this with ticket data to decide whether to hold, review, or act.
              </div>
            </div>
            <div className="rounded-2xl border border-[var(--border)] bg-white p-4">
              <div className="text-sm font-semibold text-[var(--text)]">Live summary</div>
              <div className="mt-2 text-sm text-[var(--text-muted)]">
                {observability.observability_context?.summary ?? "No live observability summary available."}
              </div>
            </div>
          </div>
        ) : (
          <div className="text-sm text-[var(--text-muted)]">Loading live observability...</div>
        )}
      </ControlSection>

      {learningSummary ? <LearningFeedbackCard data={learningSummary} /> : null}

      {analysis ? (
        <MemoryEvidenceCard
          memories={analysis.dashboard.context.retrieved_memories}
          subtitle="The analysis engine now pulls similar past cases before it suggests the next move."
          emptyText="Run a ticket analysis to see which prior cases the system used as memory evidence."
        />
      ) : null}

      <ControlSection
        title="Dependencies and probable effect"
        subtitle="This is the part that shows what the ticket depends on and what changes if you fix it or leave it open."
      >
        <div className="grid grid-cols-1 gap-4 xl:grid-cols-3">
          <div className="rounded-2xl border border-[var(--border)] bg-white p-4">
            <div className="text-sm font-semibold text-[var(--text)]">What depends on this ticket</div>
            <div className="mt-2 text-sm text-[var(--text-muted)]">
              {dependencyNarrative?.crossServer ?? "Select a ticket to see the dependency chain."}
            </div>
            <div className="mt-3 flex flex-wrap gap-2">
              {detail?.related_servers.map((server) => (
                <Link
                  key={server.id}
                  to={`/servers/${server.id}`}
                  className="rounded-full border border-[var(--border)] bg-[var(--surface-soft)] px-3 py-1 text-xs font-medium text-[var(--text)] transition hover:border-[var(--primary)] hover:text-[var(--primary-strong)]"
                >
                  Server {server.hostname}
                </Link>
              ))}
              {detail?.related_applications.map((application) => (
                <Link
                  key={application.id}
                  to={`/applications/${application.id}`}
                  className="rounded-full border border-[var(--border)] bg-[var(--surface-soft)] px-3 py-1 text-xs font-medium text-[var(--text)] transition hover:border-[var(--primary)] hover:text-[var(--primary-strong)]"
                >
                  App {application.name}
                </Link>
              ))}
            </div>
          </div>
          <div className="rounded-2xl border border-[var(--border)] bg-white p-4">
            <div className="text-sm font-semibold text-[var(--text)]">If the ticket is solved</div>
            <div className="mt-2 text-sm text-[var(--text-muted)]">{dependencyNarrative?.ifSolved ?? "No impact summary available."}</div>
            <div className="mt-3 rounded-2xl border border-[var(--border)] bg-[var(--surface-soft)] p-3 text-xs text-[var(--text-muted)]">
              In practice, a clean resolution should reduce pressure on the linked services first, then lower the incident noise that is
              feeding this ticket.
            </div>
          </div>
          <div className="rounded-2xl border border-[var(--border)] bg-white p-4">
            <div className="text-sm font-semibold text-[var(--text)]">If the ticket stays open</div>
            <div className="mt-2 text-sm text-[var(--text-muted)]">{dependencyNarrative?.ifNotSolved ?? "No impact summary available."}</div>
            <div className="mt-3 rounded-2xl border border-[var(--border)] bg-[var(--surface-soft)] p-3 text-xs text-[var(--text-muted)]">
              {dependencyNarrative?.riskPhrase ?? "The dependency chain can still reveal the blast radius if the issue continues."}
            </div>
          </div>
        </div>
        <div className="mt-4 rounded-2xl border border-[var(--border)] bg-[var(--surface-soft)] p-4 text-sm text-[var(--text-muted)]">
          Click a related server, application, or the graph view when you want to follow the dependency path in more detail. That is the
          fastest way to see whether a ticket is isolated or whether it is part of a wider multi-server problem.
        </div>
        <div className="mt-3 flex flex-wrap gap-3">
          <Link to="/analysis-builder" className="button-primary">
            Open Graph View
          </Link>
          <Link to="/topology" className="button-secondary">
            Open Topology
          </Link>
        </div>
      </ControlSection>

      <ControlSection title="Ticket Queue" subtitle="Select one or more incidents. The first selected ticket becomes the primary analysis target.">
        <div className="grid grid-cols-1 gap-4 xl:grid-cols-[22rem_1fr]">
          <div className="space-y-3">
            <div className="rounded-2xl border border-[var(--border)] bg-white p-4 shadow-sm">
              <div className="text-sm font-semibold text-[var(--text)]">Select tickets</div>
              <div className="mt-1 text-sm text-[var(--text-muted)]">
                Hold Ctrl on Windows/Linux or Cmd on Mac to choose more than one ticket.
              </div>
              <select
                multiple
                value={selectedIncidentIds}
                onChange={(event) => void handleSelectFromDropdown(event)}
                size={Math.min(Math.max(8, incidents.length), 14)}
                className="mt-3 w-full rounded-2xl border border-[var(--border)] bg-[var(--surface-soft)] p-3 text-sm text-[var(--text)] outline-none transition focus:border-[var(--primary)]"
              >
                {incidents.map((item) => (
                  <option key={item.sys_id} value={item.sys_id}>
                    {item.number} · {item.short_description ?? "No description"} · P{item.priority ?? "N/A"} · {item.state ?? "N/A"}
                  </option>
                ))}
              </select>
            </div>

            <div className="rounded-2xl border border-[var(--border)] bg-white p-4 shadow-sm">
              <div className="text-sm font-semibold text-[var(--text)]">Selected tickets</div>
              <div className="mt-2 flex flex-wrap gap-2">
                {selectedIncidentIds.length === 0 ? (
                  <div className="text-sm text-[var(--text-muted)]">No tickets selected yet.</div>
                ) : (
                  selectedIncidentIds.map((id) => {
                    const incident = incidents.find((item) => item.sys_id === id);
                    return (
                      <button
                        key={id}
                        type="button"
                        onClick={() => void handlePrimarySelect(id)}
                        className={`rounded-full border px-3 py-1 text-xs font-medium transition ${
                          selectedIncidentId === id
                            ? "border-[var(--primary)] bg-[var(--primary-soft)] text-[var(--primary-strong)]"
                            : "border-[var(--border)] bg-white text-[var(--text-soft)]"
                        }`}
                      >
                        {incident?.number ?? id}
                        {selectedIncidentId === id ? " · primary" : ""}
                      </button>
                    );
                  })
                )}
              </div>
            </div>
          </div>

          <div className="grid grid-cols-1 gap-3 md:grid-cols-2 xl:grid-cols-2">
            {incidents.map((item) => {
              const isSelected = selectedIncidentIds.includes(item.sys_id);
              const isPrimary = selectedIncidentId === item.sys_id;
              return (
                <button
                  key={item.sys_id}
                  type="button"
                  onClick={() => handleToggleIncident(item.sys_id)}
                  className={`rounded-2xl border p-4 text-left transition ${
                    isPrimary
                      ? "border-[var(--primary)] bg-[var(--primary-soft)]"
                      : isSelected
                        ? "border-[var(--border-strong)] bg-white"
                        : "border-[var(--border)] bg-white hover:bg-[var(--surface-soft)]"
                  }`}
                >
                  <div className="flex items-start justify-between gap-3">
                    <div>
                      <div className="font-medium text-[var(--text)]">{item.number}</div>
                      <div className="mt-1 text-sm text-[var(--text-muted)]">{item.short_description ?? "No description"}</div>
                    </div>
                    <div className="rounded-full border border-[var(--border)] bg-white px-2 py-1 text-[11px] uppercase tracking-wide text-[var(--text-soft)]">
                      {isPrimary ? "Primary" : isSelected ? "Selected" : "Pick"}
                    </div>
                  </div>
                  <div className="mt-2 text-xs text-[var(--text-soft)]">
                    P{item.priority ?? "N/A"} · {item.state ?? "N/A"}
                  </div>
                </button>
              );
            })}
          </div>
        </div>
      </ControlSection>

      <ControlSection title="How to use this page" subtitle="Pick one ticket, then choose what you want to do with it.">
        <div className="grid grid-cols-1 gap-4 xl:grid-cols-3">
          <div className="rounded-2xl border border-[var(--border)] bg-white p-4">
            <div className="text-sm font-semibold text-[var(--text)]">1. Select a ticket</div>
            <div className="mt-1 text-sm text-[var(--text-muted)]">
              Click any incident below or open a direct ticket with <code>?incidentId=...</code>.
            </div>
          </div>
          <div className="rounded-2xl border border-[var(--border)] bg-white p-4">
            <div className="text-sm font-semibold text-[var(--text)]">2. Inspect the evidence</div>
            <div className="mt-1 text-sm text-[var(--text-muted)]">
              Review related servers, applications, events, SLA state, and correlation confidence.
            </div>
          </div>
          <div className="rounded-2xl border border-[var(--border)] bg-white p-4">
            <div className="text-sm font-semibold text-[var(--text)]">3. Act on it</div>
            <div className="mt-1 text-sm text-[var(--text-muted)]">
              Open Action Center to remediate, Forecasting to simulate, or the ticket detail for the full record.
            </div>
          </div>
        </div>

        <div className="mt-4 flex flex-wrap gap-3">
          <button
            type="button"
            disabled={!quickLinks}
            onClick={() => {
              if (!quickLinks) return;
              navigate(quickLinks.detail);
            }}
            className="button-primary"
          >
            Open selected ticket
          </button>
          <button
            type="button"
            disabled={!quickLinks}
            onClick={() => {
              if (!quickLinks) return;
              navigate(quickLinks.actionCenter);
            }}
            className="button-secondary"
          >
            Send to Action Center
          </button>
          <button
            type="button"
            disabled={!quickLinks}
            onClick={() => {
              if (!quickLinks) return;
              navigate(quickLinks.forecasting);
            }}
            className="button-secondary"
          >
            Open Forecasting
          </button>
          <button
            type="button"
            disabled={!quickLinks}
            onClick={() => {
              if (!quickLinks) return;
              navigate(quickLinks.analysisBuilder);
            }}
            className="button-secondary"
          >
            Open Analysis Builder
          </button>
        </div>
        <div className="mt-3 text-sm text-[var(--text-muted)]">
          Direct link example:{" "}
          <Link to={`/incident-analysis?incidentId=${encodeURIComponent(selectedIncidentId ?? "")}`} className="underline">
            /incident-analysis?incidentId=...
          </Link>
        </div>
      </ControlSection>

      <ControlSection title="Ask in Natural Language" subtitle="Write a question about the selected ticket and read the result below.">
        <div className="grid grid-cols-1 gap-4 xl:grid-cols-[1fr_auto]">
          <div className="space-y-3">
            <ChapterCoachCard
              title="How to ask about a ticket"
              example="The ticket says a customer-facing database is slow, so you ask what is most likely causing the slowdown and what is safest to do first."
              mistake="Reading only the title and ignoring the related servers, applications, and events."
              nextStep="If the answer points to another system, open Action Center or Graph View with that clue."
            />
            <textarea
              value={question}
              onChange={(event) => setQuestion(event.target.value)}
              rows={4}
              className="w-full rounded-2xl border border-[var(--border)] bg-white p-4 text-sm text-[var(--text)] outline-none transition focus:border-[var(--primary)]"
              placeholder="Ask something like: What is the safest next action for this ticket?"
            />
            <div className="flex flex-wrap gap-2 text-sm">
              {[
                "What is causing this incident?",
                "What is the safest next action?",
                "What should I check first?",
              ].map((prompt) => (
                <button
                  key={prompt}
                  type="button"
                  onClick={() => setQuestion(prompt)}
                  className="button-ghost"
                >
                  {prompt}
                </button>
              ))}
            </div>
          </div>
          <div className="flex flex-col gap-3">
            <button type="button" onClick={() => void handleAsk()} disabled={asking || !detail} className="button-primary">
              {asking ? "Analyzing..." : "Ask"}
            </button>
            <Link to={`/action-center?incidentId=${encodeURIComponent(selectedIncidentId ?? "")}`} className="button-secondary">
              Open Action Center
            </Link>
          </div>
        </div>

        {analysis ? (
          <div className="mt-4 grid grid-cols-1 gap-4 xl:grid-cols-2">
            <div className="rounded-2xl border border-[var(--border)] bg-white p-4">
              <div className="text-sm font-semibold text-[var(--text)]">Answer</div>
              <div className="mt-2 space-y-3 text-sm text-[var(--text-soft)]">
                <p>
                  {analysisNarrative?.summaryText || "No summary returned."}
                </p>
                {analysisNarrative ? (
                  <>
                    <p>
                      In simple terms, {analysisNarrative.pressurePhrase}, with {analysisNarrative.loadPhrase}.
                      That is why the system recommends <span className="font-semibold text-[var(--text)]">{analysisNarrative.selectedAction}</span>.
                    </p>
                    <p>
                      The numbers behind that recommendation are: {analysisNarrative.openIncidents} open incidents,
                      pressure at {analysisNarrative.pressure.toFixed(2)}, chaos at {analysisNarrative.chaosScore.toFixed(2)},
                      and {analysisNarrative.approvalPhrase}.
                    </p>
                  </>
                ) : null}
              </div>
              <div className="mt-3 text-sm text-[var(--text-muted)]">
                Selected action: <span className="font-semibold text-[var(--text)]">{analysis.selected_action ?? "None"}</span>
              </div>
              <div className="mt-2 text-sm text-[var(--text-muted)]">
                Analysis ID: <span className="font-mono">{analysis.analysis_id}</span>
              </div>
            </div>
            <div className="rounded-2xl border border-[var(--border)] bg-white p-4">
              <div className="text-sm font-semibold text-[var(--text)]">What this means</div>
              <div className="mt-2 space-y-2 text-sm text-[var(--text-soft)]">
                <div>{analysisNarrative ? analysisNarrative.loadPhrase : "No context available."}</div>
                <div>{analysisNarrative ? analysisNarrative.pressurePhrase : "No pressure summary available."}</div>
                <div>
                  Because there {analysisNarrative?.pendingApprovals === 1 ? "is" : "are"} {analysisNarrative?.pendingApprovals ?? 0} approval
                  {analysisNarrative?.pendingApprovals === 1 ? "" : "s"} waiting, this is still a decision point rather than a fully closed action.
                </div>
                <div className="rounded-2xl border border-[var(--border)] bg-[var(--surface-soft)] p-3 text-[var(--text-muted)]">
                  Think of it like this: the system combines ticket load, pressure, and approval state to decide whether the safest move is to
                  hold, review, or act. Higher pressure and more open incidents push the recommendation toward caution.
                </div>
              </div>
            </div>
          </div>
        ) : (
          <div className="mt-4 rounded-2xl border border-dashed border-[var(--border)] bg-[var(--background)] p-4 text-sm text-[var(--text-muted)]">
            Ask a question to generate a structured answer for this ticket.
          </div>
        )}
      </ControlSection>

      {detail ? (
        <>
          <IncidentSummaryCards incident={detail} />
          <IncidentDetailPanel incident={detail} />

          <div className="grid grid-cols-1 gap-6 xl:grid-cols-3">
            <IncidentSlaStatusSection sla={detail.sla} />
            <IncidentBreachRiskCard breachRisk={detail.breach_risk} />
            <IncidentCorrelationConfidenceSection items={detail.correlation_confidence} />
          </div>

          <div className="grid grid-cols-1 gap-6 xl:grid-cols-3">
            <IncidentRelatedServersSection servers={detail.related_servers} />
            <IncidentRelatedApplicationsSection applications={detail.related_applications} />
            <IncidentRelatedEventsSection events={detail.related_events} />
          </div>
        </>
      ) : (
        <ControlSection
          title="Select a ticket to begin"
          subtitle="The list is available above. Click a ticket to load its detail and analysis panels."
        >
          <div className="rounded-2xl border border-dashed border-[var(--border)] bg-[var(--background)] p-4 text-sm text-[var(--text-muted)]">
            One or more tickets are listed above, but no ticket detail is loaded yet. Pick a ticket to open its evidence view.
          </div>
        </ControlSection>
      )}
    </ControlPageFrame>
  );
}
