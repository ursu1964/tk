import { useEffect, useMemo, useState } from "react";
import { useParams } from "react-router-dom";
import { ControlSection } from "../components/control";
import { getServer } from "../api/servers";
import { getReportPreview } from "../api/reports";
import Header from "../components/layout/Header";
import ServerDetailPanel from "../components/servers/ServerDetailPanel";
import ServerPressureCard from "../components/servers/ServerPressureCard";
import ServerRelatedApplications from "../components/servers/ServerRelatedApplications";
import ServerRelatedIncidents from "../components/servers/ServerRelatedIncidents";
import LearningFeedbackCard from "../components/reports/LearningFeedbackCard";
import LearningLoopRibbon from "../components/shared/LearningLoopRibbon";
import type { ServerDetailRead } from "../types/server";
import type { ReportLearningSummary } from "../types/report";
import { hasRouteId, missingRouteIdMessage } from "../lib/detailLoadGuards";

export default function ServerDetailPage() {
  const { serverId } = useParams();
  const [server, setServer] = useState<ServerDetailRead | null>(null);
  const [learningSummary, setLearningSummary] = useState<ReportLearningSummary | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function load() {
      if (!hasRouteId(serverId)) {
        setServer(null);
        setError(missingRouteIdMessage("Server"));
        setLoading(false);
        return;
      }
      try {
        setLoading(true);
        const result = await getServer(serverId);
        setServer(result);
        try {
          const reportPreview = await getReportPreview("7d");
          setLearningSummary(reportPreview.learning_summary);
        } catch {
          setLearningSummary(null);
        }
        setError(null);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Failed to load server detail");
        setServer(null);
      } finally {
        setLoading(false);
      }
    }

    void load();
  }, [serverId]);

  const impactNarrative = useMemo(() => {
    if (!server) return null;

    const applicationCount = server.application_count;
    const incidentCount = server.incident_count;
    const pressureCount = server.pressure?.pressure_count ?? incidentCount;
    const pressureScore = server.pressure?.pressure_score ?? 0;

    const riskPhrase =
      pressureScore >= 75 || incidentCount >= 10
        ? "this server is carrying a lot of pressure and can spread trouble quickly to the services above it"
        : pressureScore >= 40 || incidentCount >= 3
          ? "this server is under noticeable pressure and should be watched as part of the current dependency path"
          : "this server looks relatively calm and is less likely to be the main source of the current issue";

    const ifSolved =
      incidentCount === 0
        ? "If you stabilize it, the linked services should stay quiet, but there are no active incidents attached yet to prove the improvement."
        : `If you stabilize it, the ${incidentCount} related incident${incidentCount === 1 ? "" : "s"} should cool down first, which usually lowers pressure on the connected applications.`;

    const ifNotSolved =
      pressureCount === 0
        ? "If you leave it open, the main risk is that the server stays a blind spot for future problems."
        : `If you leave it open, the existing pressure can keep moving through ${applicationCount} application${applicationCount === 1 ? "" : "s"} and the related incidents may keep growing.`;

    const dependencySummary =
      applicationCount === 0
        ? "No related applications are attached yet, so the real blast radius may still be hidden elsewhere in the topology."
        : applicationCount === 1
          ? "There is one direct application link, so this server likely has a narrow but important dependency path."
          : `There are ${applicationCount} linked applications, which means this server can influence several parts of the stack at once.`;

    return {
      riskPhrase,
      ifSolved,
      ifNotSolved,
      dependencySummary,
      pressureCount,
      pressureScore,
      applicationCount,
      incidentCount,
    };
  }, [server]);

  const learningLoopNote = learningSummary
    ? `Today this server view learned which host dependencies tend to light up together and which responses calm them down.`
    : null;

  if (loading) return <div>Loading server detail...</div>;
  if (error) return <div className="text-red-600">{error}</div>;
  if (!server) return <div>Server not found.</div>;

  return (
    <div className="space-y-6">
      <Header
        title={`Server Detail: ${server.hostname}`}
        subtitle="Topology-aware infrastructure view with linked applications and incidents."
      />
      <LearningLoopRibbon note={learningLoopNote} />
      <div className="rounded-2xl border border-[var(--border)] bg-[var(--surface-soft)] p-3 text-sm text-[var(--text-muted)]">
        Start with the server summary, then use the related applications and incidents to see whether this host is a shared dependency
        or just part of the background stack.
      </div>
      <ControlSection title="CMDB context" subtitle="This is the ownership and dependency layer behind the server.">
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-4">
          <div className="rounded-2xl border border-[var(--border)] bg-white p-4">
            <div className="text-sm font-semibold text-[var(--text)]">Owner team</div>
            <div className="mt-2 text-xl font-semibold text-[var(--ink)]">{server.cmdb_context?.owner_team ?? "N/A"}</div>
          </div>
          <div className="rounded-2xl border border-[var(--border)] bg-white p-4">
            <div className="text-sm font-semibold text-[var(--text)]">Environment</div>
            <div className="mt-2 text-xl font-semibold text-[var(--ink)]">{server.cmdb_context?.environment ?? server.environment ?? "N/A"}</div>
          </div>
          <div className="rounded-2xl border border-[var(--border)] bg-white p-4">
            <div className="text-sm font-semibold text-[var(--text)]">Customer-facing</div>
            <div className="mt-2 text-xl font-semibold text-[var(--ink)]">
              {server.cmdb_context?.customer_facing ? "Yes" : "No"}
            </div>
          </div>
          <div className="rounded-2xl border border-[var(--border)] bg-white p-4">
            <div className="text-sm font-semibold text-[var(--text)]">Blast radius</div>
            <div className="mt-2 text-xl font-semibold text-[var(--ink)]">{server.cmdb_context?.blast_radius ?? "N/A"}</div>
          </div>
        </div>
        <div className="mt-4 rounded-2xl border border-[var(--border)] bg-[var(--surface-soft)] p-4 text-sm text-[var(--text-muted)]">
          {server.cmdb_context?.business_effect ??
            "The CMDB context explains how this server influences the rest of the stack and why it matters to the business."}
        </div>
      </ControlSection>

      {learningSummary ? <LearningFeedbackCard data={learningSummary} /> : null}

      <ControlSection
        title="How to read this server"
        subtitle="These values explain the role of the host, how many things depend on it, and how much incident pressure it is carrying."
      >
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-4">
          <div className="rounded-2xl border border-[var(--border)] bg-white p-4">
            <div className="text-sm font-semibold text-[var(--text)]">Hostname</div>
            <div className="mt-2 text-sm text-[var(--text-muted)]">
              The hostname is the concrete machine or virtual host. When it appears in many incident paths, it is often a shared point of
              failure.
            </div>
          </div>
          <div className="rounded-2xl border border-[var(--border)] bg-white p-4">
            <div className="text-sm font-semibold text-[var(--text)]">Environment</div>
            <div className="mt-2 text-sm text-[var(--text-muted)]">
              The environment tells you whether the host is production, test, or another tier. Production servers usually matter more when
              pressure grows.
            </div>
          </div>
          <div className="rounded-2xl border border-[var(--border)] bg-white p-4">
            <div className="text-sm font-semibold text-[var(--text)]">Application count</div>
            <div className="mt-2 text-sm text-[var(--text-muted)]">
              More applications usually mean a wider blast radius. If several apps sit on the same host, one server issue can spread
              across the stack.
            </div>
          </div>
          <div className="rounded-2xl border border-[var(--border)] bg-white p-4">
            <div className="text-sm font-semibold text-[var(--text)]">Incident count</div>
            <div className="mt-2 text-sm text-[var(--text-muted)]">
              Incident count shows how often this server already appears in active work. A higher count usually means it is part of the
              current dependency path.
            </div>
          </div>
        </div>
      </ControlSection>
      <ControlSection
        title="Dependencies and probable effect"
        subtitle="This shows what depends on the server and what changes if it is fixed or left open."
      >
        <div className="grid grid-cols-1 gap-4 xl:grid-cols-3">
          <div className="rounded-2xl border border-[var(--border)] bg-white p-4">
            <div className="text-sm font-semibold text-[var(--text)]">What depends on this server</div>
            <div className="mt-2 text-sm text-[var(--text-muted)]">
              {impactNarrative?.dependencySummary ?? "Select a server to see the dependency summary."}
            </div>
            <div className="mt-3 text-xs text-[var(--text-muted)]">
              This server links to {impactNarrative?.applicationCount ?? 0} application
              {(impactNarrative?.applicationCount ?? 0) === 1 ? "" : "s"} and {impactNarrative?.incidentCount ?? 0} incident
              {(impactNarrative?.incidentCount ?? 0) === 1 ? "" : "s"}.
            </div>
          </div>
          <div className="rounded-2xl border border-[var(--border)] bg-white p-4">
            <div className="text-sm font-semibold text-[var(--text)]">If the server is healthy</div>
            <div className="mt-2 text-sm text-[var(--text-muted)]">{impactNarrative?.ifSolved ?? "No impact summary available."}</div>
            <div className="mt-3 rounded-2xl border border-[var(--border)] bg-[var(--surface-soft)] p-3 text-xs text-[var(--text-muted)]">
              In practice, fixing the server should reduce noise on its linked incidents first, then lower pressure on the applications that
              depend on it.
            </div>
          </div>
          <div className="rounded-2xl border border-[var(--border)] bg-white p-4">
            <div className="text-sm font-semibold text-[var(--text)]">If the server stays unhealthy</div>
            <div className="mt-2 text-sm text-[var(--text-muted)]">{impactNarrative?.ifNotSolved ?? "No impact summary available."}</div>
            <div className="mt-3 rounded-2xl border border-[var(--border)] bg-[var(--surface-soft)] p-3 text-xs text-[var(--text-muted)]">
              {impactNarrative?.riskPhrase ?? "The server can still be a shared dependency if the pressure keeps growing."}
            </div>
          </div>
        </div>
      </ControlSection>
      <ServerDetailPanel server={server} />
      <ServerPressureCard pressure={server.pressure} />
      <div className="grid grid-cols-1 gap-6 xl:grid-cols-2">
        <ServerRelatedApplications data={server.related_applications} />
        <ServerRelatedIncidents data={server.related_incidents} />
      </div>
    </div>
  );
}
