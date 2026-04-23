import type { ApplicationDetailRead } from "../../types/application";

type Props = {
  application: ApplicationDetailRead;
};

export default function ApplicationDetailPanel({ application }: Props) {
  const pressurePhrase =
    application.incident_count >= 10
      ? "This application is heavily involved in incident activity and likely affects a wider operational area."
      : application.incident_count >= 3
        ? "This application has a meaningful incident footprint and should be treated as an active dependency."
        : "This application has a light incident footprint and is less likely to be the main source of current pressure.";

  return (
    <div className="rounded-2xl border bg-white p-6">
      <h2 className="mb-4 text-xl font-semibold">{application.name}</h2>
      <div className="mb-4 rounded-xl border bg-[var(--surface-soft)] p-3 text-sm text-[var(--text-muted)]">
        <div className="font-semibold text-[var(--text)]">What these numbers mean</div>
        <div className="mt-1">{pressurePhrase}</div>
        <div className="mt-1">
          The tier tells you where this app sits in the stack, the owner tells you who should respond, server count shows how broad the
          footprint is, and incident count shows how often it appears in active work.
        </div>
      </div>

      <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
        <div>
          <div className="text-xs uppercase text-gray-500">Tier</div>
          <div>{application.tier ?? "N/A"}</div>
        </div>
        <div>
          <div className="text-xs uppercase text-gray-500">Owner</div>
          <div>{application.owner ?? "N/A"}</div>
        </div>
        <div>
          <div className="text-xs uppercase text-gray-500">Server Count</div>
          <div>{application.server_count}</div>
        </div>
        <div>
          <div className="text-xs uppercase text-gray-500">Incident Count</div>
          <div>{application.incident_count}</div>
        </div>
      </div>
    </div>
  );
}
