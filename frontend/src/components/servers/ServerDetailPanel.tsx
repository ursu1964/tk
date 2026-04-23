import type { ServerDetailRead } from "../../types/server";

type Props = {
  server: ServerDetailRead;
};

export default function ServerDetailPanel({ server }: Props) {
  return (
    <div className="rounded-2xl border bg-white p-6">
      <h2 className="mb-4 text-xl font-semibold">{server.hostname}</h2>

      <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
        <div>
          <div className="text-xs uppercase text-gray-500">IP Address</div>
          <div>{server.ip_address ?? "N/A"}</div>
        </div>
        <div>
          <div className="text-xs uppercase text-gray-500">Environment</div>
          <div>{server.environment ?? "N/A"}</div>
        </div>
        <div>
          <div className="text-xs uppercase text-gray-500">Incident Count</div>
          <div>{server.incident_count}</div>
        </div>
        <div>
          <div className="text-xs uppercase text-gray-500">Application Count</div>
          <div>{server.application_count}</div>
        </div>
      </div>
    </div>
  );
}
