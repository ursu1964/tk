import { Link } from "react-router-dom";
import { useEffect, useMemo, useRef } from "react";
import * as d3 from "d3";
import type { TopologySummary } from "../../types/topology";

type LinkedIncident = {
  sys_id: string;
  number: string;
  priority: number | null;
  state: string | null;
  short_description: string | null;
};

type GraphNode = d3.SimulationNodeDatum & {
  id: string;
  kind: string;
  chaos: number;
  baseChaos: number;
  effectiveChaos: number;
};

type GraphLink = d3.SimulationLinkDatum<GraphNode> & {
  source: string;
  target: string;
};

function buildGraph(summary: TopologySummary): { nodes: GraphNode[]; links: GraphLink[] } {
  const nodes = Object.keys(summary.base_chaos).map((nodeId) => ({
    id: nodeId,
    kind: nodeId.split(":")[0] ?? "node",
    chaos: summary.effective_chaos[nodeId] ?? 0,
    baseChaos: summary.base_chaos[nodeId] ?? 0,
    effectiveChaos: summary.effective_chaos[nodeId] ?? 0,
  }));
  const links: GraphLink[] = [];
  for (const [source, targets] of Object.entries(summary.graph)) {
    for (const target of targets) {
      links.push({ source, target });
    }
  }
  return { nodes, links };
}

function nodeColor(node: GraphNode) {
  if (node.chaos >= 0.75) return "#dc2626";
  if (node.chaos >= 0.45) return "#f59e0b";
  return "#2563eb";
}

function findShortestPath(graph: TopologySummary["graph"], start: string | null, end: string | null) {
  if (!start || !end || start === end) return start && end ? [start] : [];

  const queue: string[] = [start];
  const visited = new Set<string>([start]);
  const parent = new Map<string, string>();

  while (queue.length > 0) {
    const current = queue.shift();
    if (!current) break;
    const neighbors = graph[current] ?? [];
    for (const neighbor of neighbors) {
      if (visited.has(neighbor)) continue;
      visited.add(neighbor);
      parent.set(neighbor, current);
      if (neighbor === end) {
        const path = [end];
        let cursor = end;
        while (cursor !== start) {
          const next = parent.get(cursor);
          if (!next) return [];
          path.unshift(next);
          cursor = next;
        }
        return path;
      }
      queue.push(neighbor);
    }
  }

  return [];
}

type Props = {
  summary: TopologySummary | null;
  selectedNodeId?: string | null;
  linkedIncidents?: LinkedIncident[];
};

function nodeIdOf(linkNode: string | GraphNode | { id?: string | null }) {
  if (typeof linkNode === "string") return linkNode;
  return linkNode.id ?? "";
}

export default function TopologyGraph({ summary, selectedNodeId = null, linkedIncidents = [] }: Props) {
  const svgRef = useRef<SVGSVGElement | null>(null);
  const graph = useMemo(() => (summary ? buildGraph(summary) : { nodes: [], links: [] }), [summary]);
  const hottestNodeId = useMemo(() => {
    if (!summary) return null;
    const entries = Object.entries(summary.effective_chaos);
    if (!entries.length) return null;
    return entries.reduce((best, entry) => (entry[1] > best[1] ? entry : best))[0] ?? null;
  }, [summary]);
  const shortestPath = useMemo(() => {
    if (!summary) return [];
    return findShortestPath(summary.graph, selectedNodeId, hottestNodeId);
  }, [hottestNodeId, selectedNodeId, summary]);
  const pathNumbers = useMemo(() => {
    if (!summary) return new Map<string, number>();
    return new Map(shortestPath.map((nodeId, index) => [nodeId, index + 1]));
  }, [hottestNodeId, selectedNodeId, summary]);
  const incidentPriorityBreakdown = useMemo(() => {
    const counts = { p1: 0, p2: 0, lower: 0 };
    for (const incident of linkedIncidents) {
      if (incident.priority === 1) counts.p1 += 1;
      else if (incident.priority === 2) counts.p2 += 1;
      else counts.lower += 1;
    }
    return counts;
  }, [linkedIncidents]);

  useEffect(() => {
    if (!summary || !svgRef.current) return;

    const width = 960;
    const height = 520;
    const svg = d3.select(svgRef.current);
    svg.selectAll("*").remove();
    svg.attr("viewBox", `0 0 ${width} ${height}`);

    const defs = svg.append("defs");
    const filter = defs
      .append("filter")
      .attr("id", "selected-node-glow")
      .attr("x", "-50%")
      .attr("y", "-50%")
      .attr("width", "200%")
      .attr("height", "200%");
    filter.append("feGaussianBlur").attr("stdDeviation", "4").attr("result", "coloredBlur");
    const merge = filter.append("feMerge");
    merge.append("feMergeNode").attr("in", "coloredBlur");
    merge.append("feMergeNode").attr("in", "SourceGraphic");

    const shortestPath = findShortestPath(summary.graph, selectedNodeId, hottestNodeId);
    const pathNodes = new Set(shortestPath);
    const pathEdges = new Set<string>();
    for (let index = 0; index < shortestPath.length - 1; index += 1) {
      pathEdges.add(`${shortestPath[index]}->${shortestPath[index + 1]}`);
    }

    const connectedNodes = new Set<string>();
    if (selectedNodeId) {
      connectedNodes.add(selectedNodeId);
      const outgoing = summary.graph[selectedNodeId] ?? [];
      outgoing.forEach((node) => connectedNodes.add(node));
      for (const [source, targets] of Object.entries(summary.graph)) {
        if (targets.includes(selectedNodeId)) {
          connectedNodes.add(source);
        }
      }
    }

    const linkLayer = svg.append("g");
    const nodeLayer = svg.append("g");
    const labelLayer = svg.append("g").attr("pointer-events", "none");

    const simulation = d3
      .forceSimulation(graph.nodes as d3.SimulationNodeDatum[])
      .force(
        "link",
        d3.forceLink<GraphNode, GraphLink>(graph.links).id((d) => d.id).distance((link: any) => 85 + ((summary.effective_chaos[typeof link.source === "string" ? link.source : link.source.id] ?? 0) * 70)),
      )
      .force("charge", d3.forceManyBody().strength(-220))
      .force("center", d3.forceCenter(width / 2, height / 2))
      .force("collision", d3.forceCollide().radius((d: any) => 18 + ((d.chaos ?? 0) * 10)));

    const link = linkLayer
      .selectAll("line")
      .data(graph.links)
      .join("line")
      .attr("stroke-width", (d) => {
        const sourceId = nodeIdOf(d.source as any);
        const targetId = nodeIdOf(d.target as any);
        const edgeKey = `${sourceId}->${targetId}`;
        if (pathEdges.has(edgeKey)) return 4;
        return selectedNodeId && (sourceId === selectedNodeId || targetId === selectedNodeId) ? 3 : 1.8;
      })
      .attr("stroke", (d) => {
        const sourceId = nodeIdOf(d.source as any);
        const targetId = nodeIdOf(d.target as any);
        const edgeKey = `${sourceId}->${targetId}`;
        if (pathEdges.has(edgeKey)) return "#0f172a";
        return selectedNodeId && (sourceId === selectedNodeId || targetId === selectedNodeId) ? "#1d4ed8" : "#cbd5e1";
      })
      .attr("stroke-opacity", (d) => {
        const sourceId = nodeIdOf(d.source as any);
        const targetId = nodeIdOf(d.target as any);
        const edgeKey = `${sourceId}->${targetId}`;
        if (pathEdges.has(edgeKey)) return 1;
        return selectedNodeId && (sourceId === selectedNodeId || targetId === selectedNodeId) ? 0.95 : 0.45;
      });

    const node = nodeLayer
      .selectAll("circle")
      .data(graph.nodes)
      .join("circle")
      .attr("r", (d) => {
        const base = 18 + d.chaos * 12;
        if (d.id === selectedNodeId) return base + 8;
        if (pathNodes.has(d.id)) return base + 5;
        if (selectedNodeId && connectedNodes.has(d.id)) return base + 3;
        return base;
      })
      .attr("fill", (d) => {
        if (d.id === selectedNodeId) return "#0f172a";
        if (pathNodes.has(d.id)) return "#111827";
        if (selectedNodeId && connectedNodes.has(d.id)) return nodeColor(d);
        return nodeColor(d);
      })
      .attr("stroke", (d) => {
        if (d.id === selectedNodeId) return "#ffffff";
        if (pathNodes.has(d.id)) return "#ffffff";
        if (selectedNodeId && connectedNodes.has(d.id)) return "#1d4ed8";
        return "#0f172a";
      })
      .attr("stroke-width", (d) => (d.id === selectedNodeId ? 3 : pathNodes.has(d.id) ? 2.5 : selectedNodeId && connectedNodes.has(d.id) ? 2 : 1))
      .attr("filter", (d) => (d.id === selectedNodeId || pathNodes.has(d.id) ? "url(#selected-node-glow)" : null))
      .call(
        d3
          .drag<SVGCircleElement, GraphNode>()
          .on("start", (event, d) => {
            if (!event.active) simulation.alphaTarget(0.3).restart();
            d.fx = d.x;
            d.fy = d.y;
          })
          .on("drag", (event, d) => {
            d.fx = event.x;
            d.fy = event.y;
          })
          .on("end", (event, d) => {
            if (!event.active) simulation.alphaTarget(0);
            d.fx = null;
            d.fy = null;
          }) as any,
      );

    const label = labelLayer
      .selectAll("text")
      .data(graph.nodes)
      .join("text")
      .attr("text-anchor", "middle")
      .attr("font-size", 10)
      .attr("font-size", (d) => (d.id === selectedNodeId ? 11 : 10))
      .attr("font-weight", (d) => (d.id === selectedNodeId ? 700 : 400))
      .attr("fill", (d) =>
        d.id === selectedNodeId ? "#0f172a" : pathNodes.has(d.id) ? "#0f172a" : selectedNodeId && connectedNodes.has(d.id) ? "#1d4ed8" : "#334155",
      )
      .text((d) => d.id);

    const badge = labelLayer
      .selectAll("g.path-badge")
      .data(graph.nodes.filter((d) => pathNumbers.has(d.id)))
      .join("g")
      .attr("class", "path-badge");

    badge
      .append("circle")
      .attr("r", 11)
      .attr("fill", "#0f172a")
      .attr("stroke", "#ffffff")
      .attr("stroke-width", 1.5);

    badge
      .append("text")
      .attr("text-anchor", "middle")
      .attr("dominant-baseline", "central")
      .attr("font-size", 9)
      .attr("font-weight", 700)
      .attr("fill", "#ffffff")
      .text((d) => `${pathNumbers.get(d.id) ?? ""}`);

    const heat = labelLayer
      .selectAll("rect")
      .data(graph.nodes)
      .join("rect")
      .attr("rx", 6)
      .attr("ry", 6)
      .attr("fill", "transparent");

    simulation.on("tick", () => {
      link
        .attr("x1", (d: any) => d.source.x)
        .attr("y1", (d: any) => d.source.y)
        .attr("x2", (d: any) => d.target.x)
        .attr("y2", (d: any) => d.target.y);

      node.attr("cx", (d) => d.x ?? 0).attr("cy", (d) => d.y ?? 0);

      label
        .attr("x", (d) => d.x ?? 0)
        .attr("y", (d) => (d.y ?? 0) + 34);

      heat
        .attr("x", (d) => (d.x ?? 0) - 22)
        .attr("y", (d) => (d.y ?? 0) + 12)
        .attr("width", 44)
        .attr("height", 10)
        .attr("fill", (d) => (d.chaos > 0.75 ? "#fca5a5" : d.chaos > 0.45 ? "#fde68a" : "#bfdbfe"))
        .attr("opacity", 0.9);

      badge
        .attr("transform", (d) => `translate(${(d.x ?? 0) + 24}, ${(d.y ?? 0) - 20})`)
        .attr("opacity", 0.95);
    });

    return () => {
      simulation.stop();
    };
  }, [graph.links, graph.nodes, hottestNodeId, pathNumbers, selectedNodeId, summary]);

  if (!summary) {
    return <div className="rounded-xl border p-4 text-sm text-gray-500">No topology graph available.</div>;
  }

  return (
    <div className="rounded-2xl border bg-white p-4 shadow-sm">
      <div className="mb-3 flex items-center justify-between gap-3">
        <div>
          <h3 className="text-lg font-semibold">Topology Graph</h3>
          <p className="text-sm text-gray-500">D3 force layout of the live incident and service graph.</p>
        </div>
        <div className="text-xs uppercase tracking-wide text-gray-500">Live snapshot</div>
      </div>

      <div className="mb-3 rounded-xl border bg-[var(--surface-soft)] p-3 text-sm text-[var(--text-muted)]">
        <div className="font-semibold text-[var(--text)]">What is highlighted</div>
        <div className="mt-1">
          The selected node is darker and larger. Nearby nodes and links brighten so you can see where pressure is flowing.
        </div>
        {selectedNodeId ? (
          <div className="mt-1">
            Selected node: <span className="font-semibold text-[var(--text)]">{selectedNodeId}</span>
            {linkedIncidents.length ? (
              <span>
                {" "}
                · linked incidents: <span className="font-semibold text-[var(--text)]">{linkedIncidents.length}</span>
              </span>
            ) : null}
          </div>
        ) : null}
        {selectedNodeId && hottestNodeId ? (
          <div className="mt-1">
            Shortest path to hottest node: <span className="font-semibold text-[var(--text)]">{hottestNodeId}</span>
            <span className="text-[var(--text-muted)]">
              {" "}
              {selectedNodeId === hottestNodeId ? "This is already the hottest point." : "The dark path shows the most direct propagation route."}
            </span>
          </div>
        ) : null}
      </div>

      {shortestPath.length > 0 ? (
        <div className="mb-3 rounded-xl border bg-white px-3 py-2 text-sm text-[var(--text-muted)]">
          <span className="font-semibold text-[var(--text)]">Route summary:</span>{" "}
          {shortestPath.map((nodeId, index) => (
            <span key={nodeId}>
              {index > 0 ? " -> " : ""}
              <span className="font-mono text-[var(--text)]">
                {pathNumbers.get(nodeId) ?? index + 1}:{nodeId}
              </span>
            </span>
          ))}
        </div>
      ) : null}

      <svg ref={svgRef} className="h-auto w-full overflow-visible rounded-xl bg-slate-50" />

      <div className="mt-4 grid grid-cols-1 gap-3 xl:grid-cols-2">
        <div className="rounded-xl border bg-[var(--surface-soft)] p-3">
          <div className="text-sm font-semibold text-[var(--text)]">Propagation path</div>
          <div className="mt-2 flex flex-wrap gap-2 text-xs">
            <span className="rounded-full border border-[var(--border)] bg-white px-3 py-1 text-[var(--text-muted)]">Selected node</span>
            <span className="rounded-full border border-[var(--border)] bg-white px-3 py-1 text-[var(--text-muted)]">Shortest path node</span>
            <span className="rounded-full border border-[var(--border)] bg-white px-3 py-1 text-[var(--text-muted)]">Hotspot node</span>
            <span className="rounded-full border border-[var(--border)] bg-white px-3 py-1 text-[var(--text-muted)]">Highlighted link</span>
          </div>
        </div>
        <div className="rounded-xl border bg-[var(--surface-soft)] p-3 text-sm text-[var(--text-muted)]">
          <div className="font-semibold text-[var(--text)]">Why this route matters</div>
          <div className="mt-1">
            The dark path shows the most direct way pressure can move from the node you picked to the hottest part of the graph. In
            practice, that helps you focus on the shared dependency that is most likely spreading incidents instead of treating every node
            as equally important.
          </div>
        </div>
      </div>

      {linkedIncidents.length ? (
        <div className="mt-4 rounded-xl border bg-[var(--surface-soft)] p-3">
          <div className="text-sm font-semibold text-[var(--text)]">Linked incidents for the selected node</div>
          <div className="mt-1 text-xs text-[var(--text-muted)]">
            Priority breakdown: {incidentPriorityBreakdown.p1} P1 · {incidentPriorityBreakdown.p2} P2 · {incidentPriorityBreakdown.lower} lower priority
          </div>
          <div className="mt-2 flex flex-wrap gap-2">
            {linkedIncidents.slice(0, 8).map((incident) => (
              <Link
                key={incident.sys_id}
                to={`/incident-analysis?incidentId=${encodeURIComponent(incident.sys_id)}`}
                className="rounded-full border border-[var(--border)] bg-white px-3 py-1 text-xs text-[var(--text-muted)] transition hover:border-[var(--primary)] hover:text-[var(--primary-strong)]"
              >
                {incident.number} · {incident.priority === 1 ? "P1" : incident.priority === 2 ? "P2" : incident.priority ? `P${incident.priority}` : "P?"} · {incident.state ?? "unknown"}
              </Link>
            ))}
          </div>
        </div>
      ) : null}
    </div>
  );
}
