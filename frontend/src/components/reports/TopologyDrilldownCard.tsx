import type { TopologyNodeDetail } from "../../types/topology";
import { Link } from "react-router-dom";

type Props = {
  data: TopologyNodeDetail | null;
  onSelectNode?: (nodeId: string) => void;
};

export default function TopologyDrilldownCard({ data, onSelectNode }: Props) {
  const incidentCount = data?.related_incidents.length ?? 0;
  const upstreamCount = data?.upstream.length ?? 0;
  const downstreamCount = data?.downstream.length ?? 0;
  const serverCount = data?.related_servers?.length ?? 0;
  const applicationCount = data?.related_applications?.length ?? 0;
  const pressurePhrase =
    !data
      ? "No node selected."
      : data.effective_chaos >= 0.75
        ? "This node is in a high-risk state and can spread pressure quickly."
        : data.effective_chaos >= 0.45
          ? "This node is under noticeable strain and should be watched closely."
          : "This node looks relatively stable compared with hotter parts of the graph.";

  const practicalEffect =
    !data
      ? "Select a node to see how it connects to incidents and services."
      : incidentCount === 0
        ? "The node is connected to services, but no incidents are currently linked to it."
        : incidentCount === 1
          ? "There is one linked incident, so this node is likely part of the active ticket path."
          : `${incidentCount} linked incidents suggest this node is a shared dependency and likely a blast-radius driver.`;

  const serverNarrative =
    serverCount === 0
      ? "No related servers are attached yet, so the topology graph may still be hiding the full infrastructure path."
      : serverCount === 1
        ? "This node has one linked server, which usually means the dependency path is narrow but still important."
        : `${serverCount} linked servers suggest this node can influence multiple hosts and the issue may spread across the stack.`;

  const applicationNarrative =
    applicationCount === 0
      ? "No related applications are attached yet, so the business impact may be showing up elsewhere in the graph."
      : applicationCount === 1
        ? "This node has one linked application, so the business-facing impact is probably concentrated in one service."
        : `${applicationCount} linked applications suggest the node can affect several business services at once.`;
  const ownerTeam = data?.cmdb_context?.owner_team ?? (typeof data?.metadata?.owner_team === "string" ? data.metadata.owner_team : null);
  const criticality = data?.cmdb_context?.criticality ?? (typeof data?.metadata?.criticality === "string" ? data.metadata.criticality : null);
  const customerFacing = data?.cmdb_context?.customer_facing ?? (typeof data?.metadata?.customer_facing === "boolean" ? data.metadata.customer_facing : null);
  const blastRadius = data?.cmdb_context?.blast_radius ?? (typeof data?.metadata?.blast_radius === "string" ? data.metadata.blast_radius : null);
  const businessEffect = data?.cmdb_context?.business_effect ?? (typeof data?.metadata?.business_effect === "string" ? data.metadata.business_effect : null);

  return (
    <section className="rounded-2xl border bg-white p-5 shadow-sm">
      <h2 className="mb-4 text-lg font-semibold">Topology Drilldown</h2>

      {!data ? (
        <div className="text-sm text-gray-500">Select a node to inspect its topology context.</div>
      ) : (
        <div className="space-y-4">
          <div className="rounded-xl border bg-[var(--surface-soft)] p-3 text-sm text-[var(--text-muted)]">
            <div className="font-semibold text-[var(--text)]">What this node means</div>
            <div className="mt-2">{pressurePhrase}</div>
            <div className="mt-2">{practicalEffect}</div>
          </div>

          <div className="rounded-xl border p-3">
            <div className="text-sm text-gray-500">Node</div>
            <div className="mt-1 text-lg font-semibold">{data.label}</div>
            <div className="mt-1 text-sm text-gray-600">
              {data.kind} · base {data.base_chaos.toFixed(2)} · effective {data.effective_chaos.toFixed(2)}
            </div>
            <div className="mt-2 text-sm text-gray-600">
              Upstream {upstreamCount} · downstream {downstreamCount} · related incidents {incidentCount} · related servers {serverCount} · related applications {applicationCount}
            </div>
            <div className="mt-3 rounded-lg border bg-[var(--surface-soft)] p-3 text-xs text-[var(--text-muted)]">
              <div className="font-semibold text-[var(--text)]">CMDB context</div>
              <div className="mt-1">Owner team: {ownerTeam ?? "unassigned"}</div>
              <div className="mt-1">Criticality: {criticality ?? "n/a"}</div>
              <div className="mt-1">Customer-facing: {customerFacing == null ? "n/a" : customerFacing ? "yes" : "no"}</div>
              <div className="mt-1">Blast radius: {blastRadius ?? "n/a"}</div>
              {businessEffect ? <div className="mt-1">{businessEffect}</div> : null}
            </div>
            {onSelectNode ? (
              <button
                type="button"
                className="mt-3 rounded-xl border px-3 py-2 text-sm font-medium"
                onClick={() => onSelectNode(data.node_id)}
              >
                Refresh selection
              </button>
            ) : null}
          </div>

          <div className="grid grid-cols-1 gap-3 md:grid-cols-2">
            <div className="rounded-xl border p-3">
              <div className="text-sm font-medium text-gray-600">Upstream</div>
              <div className="mt-2 space-y-1 text-sm text-gray-700">
                {data.upstream.length === 0 ? <div className="text-gray-500">None</div> : data.upstream.map((item) => <div key={item}>{item}</div>)}
              </div>
            </div>
            <div className="rounded-xl border p-3">
              <div className="text-sm font-medium text-gray-600">Downstream</div>
              <div className="mt-2 space-y-1 text-sm text-gray-700">
                {data.downstream.length === 0 ? <div className="text-gray-500">None</div> : data.downstream.map((item) => <div key={item}>{item}</div>)}
              </div>
            </div>
          </div>

          <div className="grid grid-cols-1 gap-3 md:grid-cols-2">
            <div className="rounded-xl border p-3">
              <div className="text-sm font-medium text-gray-600">Related Incidents</div>
              <div className="mt-2 space-y-2">
                {data.related_incidents.length === 0 ? (
                  <div className="text-sm text-gray-500">No incidents linked.</div>
                ) : (
                  data.related_incidents.map((incident) => (
                    <div key={incident.sys_id} className="rounded-lg border px-3 py-2 text-sm">
                      <div className="font-medium">{incident.number}</div>
                      <div className="text-gray-600">
                        {incident.priority ? `P${incident.priority}` : "Priority n/a"} · {incident.state ?? "unknown"}
                      </div>
                      <div className="text-gray-500">{incident.short_description ?? "No description"}</div>
                      <div className="mt-2 flex flex-wrap gap-2">
                        <Link to={`/incidents/${incident.sys_id}`} className="rounded-lg border px-2 py-1 text-xs font-medium">
                          Open ticket
                        </Link>
                        <Link
                          to={`/incident-analysis?incidentId=${encodeURIComponent(incident.sys_id)}`}
                          className="rounded-lg border px-2 py-1 text-xs font-medium"
                        >
                          Analyze
                        </Link>
                      </div>
                    </div>
                  ))
                )}
              </div>
            </div>

            <div className="rounded-xl border p-3">
              <div className="text-sm font-medium text-gray-600">Related Assets</div>
              <div className="mt-2 space-y-2">
                {data.related_servers?.length ? (
                  <>
                    <div className="rounded-lg border bg-[var(--surface-soft)] px-3 py-2 text-xs text-[var(--text-muted)]">
                      <div className="font-semibold text-[var(--text)]">What the server links mean</div>
                      <div className="mt-1">{serverNarrative}</div>
                    </div>
                    {data.related_servers.map((server) => (
                      <div key={server.id} className="rounded-lg border px-3 py-2 text-sm">
                        <div className="flex items-center justify-between gap-3">
                          <div className="font-medium">{server.hostname}</div>
                          <div className="text-xs uppercase tracking-wide text-gray-500">Server</div>
                        </div>
                        <div className="mt-1 text-gray-600">
                          {server.environment ?? "unknown"} · {server.ip_address ?? "no ip"}
                        </div>
                        <div className="mt-2 text-xs text-gray-500">
                          Open the server detail page to see whether this host is healthy, what depends on it, and how its pressure changes if
                          the issue is solved or left open.
                        </div>
                        <div className="mt-2 flex flex-wrap gap-2">
                          <Link to={`/servers/${server.id}`} className="rounded-lg border px-2 py-1 text-xs font-medium">
                            Open server
                          </Link>
                        </div>
                      </div>
                    ))}
                  </>
                ) : data.related_applications?.length ? (
                  <>
                    <div className="rounded-lg border bg-[var(--surface-soft)] px-3 py-2 text-xs text-[var(--text-muted)]">
                      <div className="font-semibold text-[var(--text)]">What the application links mean</div>
                      <div className="mt-1">{applicationNarrative}</div>
                    </div>
                    {data.related_applications.map((application) => (
                      <div key={application.id} className="rounded-lg border px-3 py-2 text-sm">
                        <div className="flex items-center justify-between gap-3">
                          <div className="font-medium">{application.name}</div>
                          <div className="text-xs uppercase tracking-wide text-gray-500">Application</div>
                        </div>
                        <div className="text-gray-600">
                          {application.tier ?? "unknown"} · {application.owner ?? "unassigned"}
                        </div>
                        <div className="mt-2 text-xs text-gray-500">
                          Open the application detail page to see the same healthy / unhealthy impact summary and the linked servers or
                          incidents behind it.
                        </div>
                        <div className="mt-2 flex flex-wrap gap-2">
                          <Link to={`/applications/${application.id}`} className="rounded-lg border px-2 py-1 text-xs font-medium">
                            Open application
                          </Link>
                        </div>
                      </div>
                    ))}
                  </>
                ) : (
                  <div className="text-sm text-gray-500">No assets linked.</div>
                )}
              </div>
            </div>
          </div>
        </div>
      )}
    </section>
  );
}
