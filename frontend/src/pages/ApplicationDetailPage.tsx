import { useEffect, useMemo, useState } from "react";
import { useParams } from "react-router-dom";
import { ControlSection } from "../components/control";
import { getApplication } from "../api/applications";
import { getReportPreview } from "../api/reports";
import ApplicationPressureCard from "../components/applications/ApplicationPressureCard";
import Header from "../components/layout/Header";
import ApplicationDetailPanel from "../components/applications/ApplicationDetailPanel";
import ApplicationRelatedIncidents from "../components/applications/ApplicationRelatedIncidents";
import ApplicationRelatedServers from "../components/applications/ApplicationRelatedServers";
import LearningFeedbackCard from "../components/reports/LearningFeedbackCard";
import LearningLoopRibbon from "../components/shared/LearningLoopRibbon";
import type { ApplicationDetailRead } from "../types/application";
import type { ReportLearningSummary } from "../types/report";
import { hasRouteId, missingRouteIdMessage } from "../lib/detailLoadGuards";

export default function ApplicationDetailPage() {
  const { applicationId } = useParams();
  const [application, setApplication] = useState<ApplicationDetailRead | null>(null);
  const [learningSummary, setLearningSummary] = useState<ReportLearningSummary | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function load() {
      if (!hasRouteId(applicationId)) {
        setApplication(null);
        setError(missingRouteIdMessage("Application"));
        setLoading(false);
        return;
      }
      try {
        setLoading(true);
        const result = await getApplication(applicationId);
        setApplication(result);
        try {
          const reportPreview = await getReportPreview("7d");
          setLearningSummary(reportPreview.learning_summary);
        } catch {
          setLearningSummary(null);
        }
        setError(null);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Failed to load application detail");
        setApplication(null);
      } finally {
        setLoading(false);
      }
    }

    void load();
  }, [applicationId]);

  const impactNarrative = useMemo(() => {
    if (!application) return null;

    const serverCount = application.related_servers.length;
    const incidentCount = application.related_incidents.length;
    const pressureCount = application.pressure?.pressure_count ?? application.incident_count;
    const pressureScore = application.pressure?.pressure_score ?? 0;

    const riskPhrase =
      pressureScore >= 75 || incidentCount >= 10
        ? "this application is a hot dependency and can spread impact quickly across the stack"
        : pressureScore >= 40 || incidentCount >= 3
          ? "this application is under meaningful pressure and should be watched as part of the active path"
          : "this application looks relatively calm and is less likely to be the main source of the current issue";

    const ifSolved =
      incidentCount === 0
        ? "If you solve it, the ticket count tied to this application should stay quiet, but there are no linked incidents to confirm the improvement yet."
        : `If you solve it, the ${incidentCount} related incident${incidentCount === 1 ? "" : "s"} should cool down first, which usually reduces follow-on noise on the linked servers and teams.`;

    const ifNotSolved =
      pressureCount === 0
        ? "If you leave it open, the main risk is that the application keeps being a blind spot for future tickets."
        : `If you leave it open, the existing pressure can keep moving across ${serverCount} server${serverCount === 1 ? "" : "s"} and the related incidents may keep piling up.`;

    const dependencySummary =
      serverCount === 0
        ? "No related servers are attached yet, so the app may be hiding its real dependency path elsewhere."
        : serverCount === 1
          ? "There is one direct server link, so this app likely has a narrow but important dependency path."
          : `There are ${serverCount} linked servers, which means this app can influence several parts of the environment at once.`;

    return {
      riskPhrase,
      ifSolved,
      ifNotSolved,
      dependencySummary,
      pressureCount,
      pressureScore,
      serverCount,
      incidentCount,
    };
  }, [application]);

  const learningLoopNote = learningSummary
    ? `Today this application view learned where pressure tends to cluster around the service and what usually helps.`
    : null;

  if (loading) return <div>Loading application detail...</div>;
  if (error) return <div className="text-red-600">{error}</div>;
  if (!application) return <div>Application not found.</div>;

  return (
    <div className="space-y-6">
      <Header
        title={`Application Detail: ${application.name}`}
        subtitle="Topology-aware application view with linked servers and incidents."
      />
      <LearningLoopRibbon note={learningLoopNote} />
      <div className="rounded-2xl border border-[var(--border)] bg-[var(--surface-soft)] p-3 text-sm text-[var(--text-muted)]">
        Start with the application summary, then use the related servers and incidents to see whether this app is part of a wider
        pressure pattern.
      </div>
      <ControlSection title="CMDB context" subtitle="This is the ownership and dependency layer behind the application.">
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-4">
          <div className="rounded-2xl border border-[var(--border)] bg-white p-4">
            <div className="text-sm font-semibold text-[var(--text)]">Owner team</div>
            <div className="mt-2 text-xl font-semibold text-[var(--ink)]">{application.cmdb_context?.owner_team ?? application.owner ?? "N/A"}</div>
          </div>
          <div className="rounded-2xl border border-[var(--border)] bg-white p-4">
            <div className="text-sm font-semibold text-[var(--text)]">Tier</div>
            <div className="mt-2 text-xl font-semibold text-[var(--ink)]">{application.cmdb_context?.tier ?? application.tier ?? "N/A"}</div>
          </div>
          <div className="rounded-2xl border border-[var(--border)] bg-white p-4">
            <div className="text-sm font-semibold text-[var(--text)]">Customer-facing</div>
            <div className="mt-2 text-xl font-semibold text-[var(--ink)]">
              {application.cmdb_context?.customer_facing ? "Yes" : "No"}
            </div>
          </div>
          <div className="rounded-2xl border border-[var(--border)] bg-white p-4">
            <div className="text-sm font-semibold text-[var(--text)]">Blast radius</div>
            <div className="mt-2 text-xl font-semibold text-[var(--ink)]">{application.cmdb_context?.blast_radius ?? "N/A"}</div>
          </div>
        </div>
        <div className="mt-4 rounded-2xl border border-[var(--border)] bg-[var(--surface-soft)] p-4 text-sm text-[var(--text-muted)]">
          {application.cmdb_context?.business_effect ??
            "The CMDB context explains how this application influences the rest of the stack and why it matters to the business."}
        </div>
      </ControlSection>

      {learningSummary ? <LearningFeedbackCard data={learningSummary} /> : null}

      <ControlSection
        title="How to read this application"
        subtitle="These values tell you how broad the footprint is, who owns it, and how strongly it is tied to active incidents."
      >
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-4">
          <div className="rounded-2xl border border-[var(--border)] bg-white p-4">
            <div className="text-sm font-semibold text-[var(--text)]">Tier</div>
            <div className="mt-2 text-sm text-[var(--text-muted)]">
              The tier tells you where this app lives in the stack. Lower or business-facing tiers usually matter more when incidents reach
              customers.
            </div>
          </div>
          <div className="rounded-2xl border border-[var(--border)] bg-white p-4">
            <div className="text-sm font-semibold text-[var(--text)]">Owner</div>
            <div className="mt-2 text-sm text-[var(--text-muted)]">
              The owner tells you which team is responsible. In practice, this is who should respond first if the app becomes part of the
              incident path.
            </div>
          </div>
          <div className="rounded-2xl border border-[var(--border)] bg-white p-4">
            <div className="text-sm font-semibold text-[var(--text)]">Server count</div>
            <div className="mt-2 text-sm text-[var(--text-muted)]">
              More servers usually mean more places to inspect and more ways for the issue to spread. Fewer servers usually mean a narrower
              blast radius.
            </div>
          </div>
          <div className="rounded-2xl border border-[var(--border)] bg-white p-4">
            <div className="text-sm font-semibold text-[var(--text)]">Incident count</div>
            <div className="mt-2 text-sm text-[var(--text-muted)]">
              Incident count shows how often the application appears in active work. A higher count means it is more likely to be part of
              the current pressure pattern.
            </div>
          </div>
        </div>
      </ControlSection>

      <ControlSection
        title="Dependencies and probable effect"
        subtitle="This shows what the app depends on and what changes if it is fixed or left open."
      >
        <div className="grid grid-cols-1 gap-4 xl:grid-cols-3">
          <div className="rounded-2xl border border-[var(--border)] bg-white p-4">
            <div className="text-sm font-semibold text-[var(--text)]">What depends on this app</div>
            <div className="mt-2 text-sm text-[var(--text-muted)]">
              {impactNarrative?.dependencySummary ?? "Select an application to see the dependency summary."}
            </div>
            <div className="mt-3 flex flex-wrap gap-2">
              {application.related_servers.map((server) => (
                <a
                  key={server.id}
                  href={`/servers/${server.id}`}
                  className="rounded-full border border-[var(--border)] bg-[var(--surface-soft)] px-3 py-1 text-xs font-medium text-[var(--text)] transition hover:border-[var(--primary)] hover:text-[var(--primary-strong)]"
                >
                  Server {server.hostname}
                </a>
              ))}
              {application.related_incidents.map((incident) => (
                <a
                  key={incident.sys_id}
                  href={`/incident-analysis?incidentId=${incident.sys_id}`}
                  className="rounded-full border border-[var(--border)] bg-[var(--surface-soft)] px-3 py-1 text-xs font-medium text-[var(--text)] transition hover:border-[var(--primary)] hover:text-[var(--primary-strong)]"
                >
                  Incident {incident.number}
                </a>
              ))}
            </div>
          </div>
          <div className="rounded-2xl border border-[var(--border)] bg-white p-4">
            <div className="text-sm font-semibold text-[var(--text)]">If the app is solved</div>
            <div className="mt-2 text-sm text-[var(--text-muted)]">{impactNarrative?.ifSolved ?? "No impact summary available."}</div>
            <div className="mt-3 rounded-2xl border border-[var(--border)] bg-[var(--surface-soft)] p-3 text-xs text-[var(--text-muted)]">
              In practice, fixing the app should reduce noise on its linked incidents first, then lower pressure on the services that
              depend on it.
            </div>
          </div>
          <div className="rounded-2xl border border-[var(--border)] bg-white p-4">
            <div className="text-sm font-semibold text-[var(--text)]">If the app stays open</div>
            <div className="mt-2 text-sm text-[var(--text-muted)]">{impactNarrative?.ifNotSolved ?? "No impact summary available."}</div>
            <div className="mt-3 rounded-2xl border border-[var(--border)] bg-[var(--surface-soft)] p-3 text-xs text-[var(--text-muted)]">
              {impactNarrative?.riskPhrase ?? "The app can still be a shared dependency if the pressure keeps growing."}
            </div>
          </div>
        </div>
      </ControlSection>

      <ApplicationDetailPanel application={application} />
      <ApplicationPressureCard pressure={application.pressure} />
      <div className="grid grid-cols-1 gap-6 xl:grid-cols-2">
        <ApplicationRelatedServers data={application.related_servers} />
        <ApplicationRelatedIncidents data={application.related_incidents} />
      </div>
    </div>
  );
}
