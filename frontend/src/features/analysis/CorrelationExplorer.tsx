import { useEffect, useMemo, useState } from "react";
import { getCorrelations, getIncidentCorrelations } from "../../api/correlations";
import type {
  CorrelationItem,
  CorrelationListResponse,
  IncidentCorrelationResponse,
} from "../../types/correlations";
import Panel from "../../components/shared/Panel";
import ChartShell from "../../components/shared/ChartShell";
import EmptyState from "../../components/shared/EmptyState";
import MetricCard from "../../components/shared/MetricCard";
import StatusPill from "../../components/shared/StatusPill";

type Filters = {
  entity: string;
  confidenceMin: string;
  startAt: string;
  endAt: string;
};

function confidenceTone(value: number) {
  if (value >= 0.85) return "stable" as const;
  if (value >= 0.6) return "warning" as const;
  return "critical" as const;
}

function nodeColor(kind: string) {
  if (kind === "correlation") return "#111827";
  if (kind === "incident") return "#2563eb";
  return "#7c3aed";
}

function GraphView({ graph }: { graph: IncidentCorrelationResponse["graph"] | CorrelationItem["graph"] }) {
  const nodes = graph.nodes;
  const edges = graph.edges;
  const width = 760;
  const height = 420;
  const centerX = width / 2;
  const centerY = height / 2;
  const radius = Math.min(width, height) / 3;

  const positions = useMemo(() => {
    if (nodes.length === 0) return new Map<string, { x: number; y: number }>();
    const correlation = nodes.find((node) => node.kind === "correlation") ?? nodes[0];
    const others = nodes.filter((node) => node.id !== correlation.id);
    const map = new Map<string, { x: number; y: number }>();
    map.set(correlation.id, { x: centerX, y: centerY });
    others.forEach((node, index) => {
      const angle = (2 * Math.PI * index) / Math.max(others.length, 1);
      map.set(node.id, {
        x: centerX + radius * Math.cos(angle),
        y: centerY + radius * Math.sin(angle),
      });
    });
    return map;
  }, [nodes]);

  return (
    <svg viewBox={`0 0 ${width} ${height}`} className="h-[420px] w-full rounded-xl bg-slate-50">
      {edges.map((edge) => {
        const source = positions.get(edge.source);
        const target = positions.get(edge.target);
        if (!source || !target) return null;
        return <line key={`${edge.source}-${edge.target}`} x1={source.x} y1={source.y} x2={target.x} y2={target.y} stroke="#cbd5e1" strokeWidth={2} />;
      })}
      {nodes.map((node) => {
        const position = positions.get(node.id);
        if (!position) return null;
        const size = 16 + Math.min(node.weight * 10, 18);
        return (
          <g key={node.id}>
            <circle cx={position.x} cy={position.y} r={size} fill={nodeColor(node.kind)} opacity={node.kind === "correlation" ? 1 : 0.88} />
            <text x={position.x} y={position.y + size + 14} textAnchor="middle" className="fill-slate-700" fontSize="11">
              {node.label}
            </text>
          </g>
        );
      })}
    </svg>
  );
}

export default function CorrelationExplorer() {
  const [filters, setFilters] = useState<Filters>({
    entity: "",
    confidenceMin: "0.0",
    startAt: "",
    endAt: "",
  });
  const [catalog, setCatalog] = useState<CorrelationListResponse | null>(null);
  const [selected, setSelected] = useState<CorrelationItem | null>(null);
  const [detail, setDetail] = useState<IncidentCorrelationResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [detailLoading, setDetailLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function loadCatalog() {
      try {
        setLoading(true);
        const result = await getCorrelations({
          entity: filters.entity.trim() || undefined,
          confidence_min: Number(filters.confidenceMin) || 0,
          start_at: filters.startAt || undefined,
          end_at: filters.endAt || undefined,
          limit: 50,
        });
        setCatalog(result);
        setSelected((current) => {
          if (!current) return result.items[0] ?? null;
          return result.items.find((item) => item.correlation_id === current.correlation_id) ?? result.items[0] ?? null;
        });
        setError(null);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Failed to load correlations");
      } finally {
        setLoading(false);
      }
    }

    void loadCatalog();
  }, [filters.endAt, filters.entity, filters.confidenceMin, filters.startAt]);

  useEffect(() => {
    async function loadDetail() {
      if (!selected?.primary_incident_id) {
        setDetail(null);
        return;
      }
      try {
        setDetailLoading(true);
        setDetail(await getIncidentCorrelations(selected.primary_incident_id));
      } catch (err) {
        setError(err instanceof Error ? err.message : "Failed to load correlation detail");
      } finally {
        setDetailLoading(false);
      }
    }

    void loadDetail();
  }, [selected?.primary_incident_id]);

  if (loading) {
    return <div className="p-6">Loading correlations...</div>;
  }

  if (error) {
    return <div className="p-6 text-red-600">Failed to load correlations: {error}</div>;
  }

  if (!catalog) {
    return <EmptyState title="No correlations available" description="The backend returned no correlation catalog." />;
  }

  const summary = catalog.summary;
  const selectedTone = confidenceTone(selected?.confidence ?? 0);

  return (
    <div className="space-y-6">
      <Panel
        title="Correlation Explorer"
        subtitle="Incident/event correlation groups with confidence, filters, and graph/table drill-down."
        action={<StatusPill label={`Average confidence ${(summary.average_confidence * 100).toFixed(0)}%`} tone={confidenceTone(summary.average_confidence)} />}
      >
        <div className="grid grid-cols-1 gap-3 md:grid-cols-4">
          <MetricCard label="Correlations" value={summary.total_correlations} />
          <MetricCard label="Incidents" value={summary.total_incidents} />
          <MetricCard label="Events" value={summary.total_events} />
          <MetricCard label="Average confidence" value={`${(summary.average_confidence * 100).toFixed(1)}%`} />
        </div>
      </Panel>

      <Panel title="Filters" subtitle="Narrow by entity, confidence, and time window.">
        <div className="grid grid-cols-1 gap-4 md:grid-cols-4">
          <label className="space-y-2 text-sm font-medium text-gray-700">
            <div>Entity</div>
            <input
              className="w-full rounded-xl border px-3 py-2"
              value={filters.entity}
              onChange={(event) => setFilters((current) => ({ ...current, entity: event.target.value }))}
              placeholder="incident number, source, correlation id"
            />
          </label>
          <label className="space-y-2 text-sm font-medium text-gray-700">
            <div>Confidence min</div>
            <input
              type="number"
              min={0}
              max={1}
              step={0.05}
              className="w-full rounded-xl border px-3 py-2"
              value={filters.confidenceMin}
              onChange={(event) => setFilters((current) => ({ ...current, confidenceMin: event.target.value }))}
            />
          </label>
          <label className="space-y-2 text-sm font-medium text-gray-700">
            <div>Start time</div>
            <input
              type="datetime-local"
              className="w-full rounded-xl border px-3 py-2"
              value={filters.startAt}
              onChange={(event) => setFilters((current) => ({ ...current, startAt: event.target.value }))}
            />
          </label>
          <label className="space-y-2 text-sm font-medium text-gray-700">
            <div>End time</div>
            <input
              type="datetime-local"
              className="w-full rounded-xl border px-3 py-2"
              value={filters.endAt}
              onChange={(event) => setFilters((current) => ({ ...current, endAt: event.target.value }))}
            />
          </label>
        </div>
      </Panel>

      <div className="grid grid-cols-1 gap-6 xl:grid-cols-[420px_minmax(0,1fr)]">
        <Panel title="Correlation Groups" subtitle="Sorted by live confidence and linked volume.">
          <div className="max-h-[760px] space-y-3 overflow-auto pr-1">
            {catalog.items.length === 0 ? (
              <EmptyState title="No matching correlations" description="Try broadening the filters." />
            ) : (
              catalog.items.map((item) => (
                <button
                  key={item.correlation_id}
                  type="button"
                  onClick={() => setSelected(item)}
                  className={`w-full rounded-xl border p-4 text-left transition ${
                    selected?.correlation_id === item.correlation_id ? "border-slate-900 bg-slate-50" : "hover:bg-slate-50"
                  }`}
                >
                  <div className="flex items-start justify-between gap-3">
                    <div>
                      <div className="font-semibold">{item.entity ?? item.primary_incident_number ?? item.correlation_id}</div>
                      <div className="mt-1 text-xs uppercase tracking-wide text-gray-500">{item.correlation_id}</div>
                    </div>
                    <StatusPill label={item.confidence_level} tone={confidenceTone(item.confidence)} />
                  </div>
                  <div className="mt-3 grid grid-cols-3 gap-2 text-sm text-gray-600">
                    <div>Incidents {item.incident_count}</div>
                    <div>Events {item.event_count}</div>
                    <div>{item.latest_event_time ? new Date(item.latest_event_time).toLocaleString() : "n/a"}</div>
                  </div>
                </button>
              ))
            )}
          </div>
        </Panel>

        <div className="space-y-6">
          <Panel
            title="Correlation Graph"
            subtitle={selected ? `${selected.entity ?? selected.correlation_id} · ${selected.confidence_level}` : "Select a group to inspect."}
            action={<StatusPill label={selected?.confidence_level ?? "n/a"} tone={selectedTone} />}
          >
            {selected ? <GraphView graph={detail?.graph ?? selected.graph} /> : <EmptyState title="No selection" />}
            {detailLoading ? <div className="mt-3 text-sm text-gray-500">Loading correlation detail...</div> : null}
          </Panel>

          <div className="grid grid-cols-1 gap-6 xl:grid-cols-2">
            <Panel title="Related Incidents" subtitle="Confidence and state across the correlation group.">
              <div className="space-y-2">
                {(detail?.related_incidents ?? selected?.incidents ?? []).map((incident) => (
                  <div key={incident.incident_id} className="rounded-xl border p-3 text-sm">
                    <div className="flex items-center justify-between gap-3">
                      <div className="font-medium">{incident.number}</div>
                      <StatusPill label={incident.confidence_level} tone={confidenceTone(incident.confidence)} />
                    </div>
                    <div className="mt-1 text-gray-600">
                      priority {incident.priority ?? "n/a"} · state {incident.state ?? "n/a"} · confidence {(incident.confidence * 100).toFixed(1)}%
                    </div>
                  </div>
                ))}
              </div>
            </Panel>

            <Panel title="Related Events" subtitle="Live event rows linked to the selected correlation.">
              <div className="space-y-2">
                {(detail?.related_events ?? selected?.events ?? []).map((event) => (
                  <div key={event.event_id} className="rounded-xl border p-3 text-sm">
                    <div className="font-medium">{event.source ?? event.event_id}</div>
                    <div className="mt-1 text-gray-600">
                      severity {event.severity ?? "n/a"} · {event.event_time ? new Date(event.event_time).toLocaleString() : "n/a"}
                    </div>
                    {event.message ? <div className="mt-1 text-gray-500">{event.message}</div> : null}
                  </div>
                ))}
              </div>
            </Panel>
          </div>
        </div>
      </div>
    </div>
  );
}
