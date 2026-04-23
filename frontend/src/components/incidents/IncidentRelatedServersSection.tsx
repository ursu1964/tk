import { Link } from "react-router-dom";
import type { IncidentRelatedServer } from "../../types/incident";

type Props = {
  servers: IncidentRelatedServer[];
};

export default function IncidentRelatedServersSection({ servers }: Props) {
  return (
    <section className="rounded-2xl border bg-white p-4 shadow-sm">
      <h2 className="mb-4 text-lg font-semibold">Related Servers</h2>

      {servers.length === 0 ? (
        <div className="text-sm text-gray-500">No related servers found.</div>
      ) : (
        <div className="space-y-3">
          {servers.map((server) => (
            <div key={server.id} className="rounded-xl border p-3">
              <Link
                to={`/servers/${server.id}`}
                className="text-sm font-semibold text-blue-600 hover:underline"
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

