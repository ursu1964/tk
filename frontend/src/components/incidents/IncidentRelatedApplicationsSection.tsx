import { Link } from "react-router-dom";
import type { IncidentRelatedApplication } from "../../types/incident";

type Props = {
  applications: IncidentRelatedApplication[];
};

export default function IncidentRelatedApplicationsSection({ applications }: Props) {
  return (
    <section className="analytics-surface surface-card p-4">
      <div className="analytics-surface__header">
        <div>
          <div className="analytics-surface__eyebrow">Related applications</div>
          <h3 className="analytics-surface__title">Applications tied to this incident</h3>
        </div>
      </div>

      {applications.length === 0 ? (
        <div className="text-sm text-gray-500">No related applications found.</div>
      ) : (
        <div className="space-y-3">
          {applications.map((application) => (
            <div key={application.id} className="rounded-xl border border-[var(--border)] bg-white p-3">
              <Link
                to={`/applications/${application.id}`}
                className="text-sm font-semibold text-[var(--primary-strong)] hover:underline"
              >
                {application.name}
              </Link>
              <div className="mt-1 text-sm text-gray-600">
                {application.tier ?? "No tier"} · {application.owner ?? "No owner"}
              </div>
            </div>
          ))}
        </div>
      )}
    </section>
  );
}
