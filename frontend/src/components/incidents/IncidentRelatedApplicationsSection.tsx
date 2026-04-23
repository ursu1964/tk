import { Link } from "react-router-dom";
import type { IncidentRelatedApplication } from "../../types/incident";

type Props = {
  applications: IncidentRelatedApplication[];
};

export default function IncidentRelatedApplicationsSection({ applications }: Props) {
  return (
    <section className="rounded-2xl border bg-white p-4 shadow-sm">
      <h2 className="mb-4 text-lg font-semibold">Related Applications</h2>

      {applications.length === 0 ? (
        <div className="text-sm text-gray-500">No related applications found.</div>
      ) : (
        <div className="space-y-3">
          {applications.map((application) => (
            <div key={application.id} className="rounded-xl border p-3">
              <Link
                to={`/applications/${application.id}`}
                className="text-sm font-semibold text-blue-600 hover:underline"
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

