import { Link } from "react-router-dom";
import type { IncidentRelatedServer } from "../../types/incident";

type Props = {
  servers: IncidentRelatedServer[];
};

export default function IncidentRelatedServersSection({ servers }: Props) {
  return (
    <section className="analytics-surface surface-card p-4">
      <div className="analytics-surface__header">
        <div>
          <div className="analytics-surface__eyebrow">Related servers</div>
          <h3 className="analytics-surface__title">Servers tied to this incident</h3>
        </div>
      </div>

      {servers.length === 0 ? (
        <div className="text-sm text-gray-500">No related servers found.</div>
      ) : (
        <div className="space-y-3">
          {servers.map((server) => (
            <div key={server.id} className="rounded-xl border border-[var(--border)] bg-white p-3">
              <Link
                to={`/servers/${server.id}`}
                className="text-sm font-semibold text-[var(--primary-strong)] hover:underline"
              >
                {server.hostname}
              </Link>
              <div className="mt-1 text-sm text-gray-600">
                {server.ip_address ?? "No IP"} · {server.environment ?? "Unknown env"}
              </div>
            </div>
          ))}
        </div>
      )}
    </section>
  );
}
