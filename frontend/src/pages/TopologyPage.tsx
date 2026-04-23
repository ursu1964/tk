import { useEffect, useState } from "react";
import { ControlSection } from "../components/control";
import { getReportPreview } from "../api/reports";
import Header from "../components/layout/Header";
import TopologyGraph from "../components/graph/TopologyGraph";
import TopologyDrilldownCard from "../components/reports/TopologyDrilldownCard";
import LearningFeedbackCard from "../components/reports/LearningFeedbackCard";
import LearningLoopRibbon from "../components/shared/LearningLoopRibbon";
import { getTopologyNode, getTopologySummary } from "../api/topology";
import type { TopologyNodeDetail, TopologySummary } from "../types/topology";
import type { ReportLearningSummary } from "../types/report";

export default function TopologyPage() {
  const [summary, setSummary] = useState<TopologySummary | null>(null);
  const [selectedNodeId, setSelectedNodeId] = useState<string | null>(null);
  const [nodeDetail, setNodeDetail] = useState<TopologyNodeDetail | null>(null);
  const [learningSummary, setLearningSummary] = useState<ReportLearningSummary | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function load() {
      try {
        setLoading(true);
        const data = await getTopologySummary();
        setSummary(data);
        try {
          const reportPreview = await getReportPreview("7d");
          setLearningSummary(reportPreview.learning_summary);
        } catch {
          setLearningSummary(null);
        }
        const firstNode = data.critical_nodes[0]?.node ?? Object.keys(data.effective_chaos)[0] ?? null;
        setSelectedNodeId(firstNode);
        if (firstNode) {
          setNodeDetail(await getTopologyNode(firstNode));
        } else {
          setNodeDetail(null);
        }
      } catch (err) {
        setError(err instanceof Error ? err.message : "Failed to load topology");
      } finally {
        setLoading(false);
      }
    }

    void load();
  }, []);

  async function handleSelectNode(nodeId: string) {
    try {
      setSelectedNodeId(nodeId);
      setNodeDetail(await getTopologyNode(nodeId));
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load node detail");
    }
  }

  function describeCriticalNode(baseChaos: number, effectiveChaos: number, incidentCount?: number) {
    const risk =
      effectiveChaos >= 0.75
        ? "high-risk and likely to spread pressure quickly"
        : effectiveChaos >= 0.45
          ? "under noticeable strain and worth watching"
          : "relatively stable compared with the hottest nodes";
    const incidents =
      typeof incidentCount === "number"
        ? incidentCount === 0
          ? "No direct incidents are linked yet."
          : incidentCount === 1
            ? "One ticket is linked, so this node is already part of active work."
            : `${incidentCount} tickets are linked, which usually means this node is part of a shared dependency path.`
        : "";

    return {
      risk,
      incidents,
      practical:
        effectiveChaos >= 0.75
          ? "If this node cools down, the blast radius usually shrinks fast."
          : effectiveChaos >= 0.45
            ? "If this node gets hotter, it may be the next place pressure spreads."
            : "If this node stays calm, the problem is probably higher or lower in the graph.",
      label: `Base ${baseChaos.toFixed(2)} · effective ${effectiveChaos.toFixed(2)}`,
    };
  }

  const learningLoopNote = learningSummary
    ? `Today Topology learned which paths and interventions actually shrink blast radius.`
    : null;

  if (loading) {
    return <div className="p-6">Loading topology...</div>;
  }

  if (error) {
    return <div className="p-6 text-red-600">Failed to load topology: {error}</div>;
  }

  return (
    <div className="space-y-6">
      <Header
        title="Topology"
        subtitle="Local-first service graph with incident links and topology-aware risk."
      />
      <LearningLoopRibbon note={learningLoopNote} />
      <div className="rounded-2xl border border-[var(--border)] bg-[var(--surface-soft)] p-3 text-sm text-[var(--text-muted)]">
        Start with the critical nodes, then open the graph and drill into the node that looks hottest or has the most linked incidents.
      </div>

      <ControlSection
        title="What the topology numbers mean"
        subtitle="This page helps you understand how the dependency graph is shaped and what it means for the incident you are investigating."
      >
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-4">
          <div className="rounded-2xl border border-[var(--border)] bg-white p-4">
            <div className="text-sm font-semibold text-[var(--text)]">How big the map is</div>
            <div className="mt-2 text-2xl font-semibold text-[var(--ink)]">{summary?.node_count ?? 0}</div>
            <div className="mt-2 text-sm text-[var(--text-muted)]">
              These are the systems and services in the graph. A bigger map gives you more places to inspect, but it also means the issue
              can hide in more spots.
            </div>
          </div>
          <div className="rounded-2xl border border-[var(--border)] bg-white p-4">
            <div className="text-sm font-semibold text-[var(--text)]">How many connections exist</div>
            <div className="mt-2 text-2xl font-semibold text-[var(--ink)]">{summary?.edge_count ?? 0}</div>
            <div className="mt-2 text-sm text-[var(--text-muted)]">
              These are the links between systems. More connections usually means the problem can move faster and has more paths to spread.
            </div>
          </div>
          <div className="rounded-2xl border border-[var(--border)] bg-white p-4">
            <div className="text-sm font-semibold text-[var(--text)]">How unstable the system feels</div>
            <div className="mt-2 text-2xl font-semibold text-[var(--ink)]">{summary?.system_chaos.toFixed(2) ?? "0.00"}</div>
            <div className="mt-2 text-sm text-[var(--text-muted)]">
              Higher chaos means the environment is more unstable. When this number rises, the safest move is usually to be more careful with
              changes.
            </div>
          </div>
          <div className="rounded-2xl border border-[var(--border)] bg-white p-4">
            <div className="text-sm font-semibold text-[var(--text)]">Where to start first</div>
            <div className="mt-2 text-2xl font-semibold text-[var(--ink)]">{summary?.critical_nodes.length ?? 0}</div>
            <div className="mt-2 text-sm text-[var(--text-muted)]">
              These are the nodes with the strongest risk signals. They are usually the best starting point when you want to reduce blast
              radius quickly.
            </div>
          </div>
        </div>
      </ControlSection>

      <ControlSection
        title="How incidents are linked in the graph"
        subtitle="Each node can collect incidents, and the links show how pressure can move upstream or downstream through the system."
      >
        <div className="grid grid-cols-1 gap-4 xl:grid-cols-3">
          <div className="rounded-2xl border border-[var(--border)] bg-white p-4">
            <div className="text-sm font-semibold text-[var(--text)]">Upstream</div>
            <div className="mt-2 text-sm text-[var(--text-muted)]">
              Upstream nodes are the dependencies that feed this node. If a node is hot but its upstream parent is hotter, the source of the
              problem may be higher in the graph.
            </div>
          </div>
          <div className="rounded-2xl border border-[var(--border)] bg-white p-4">
            <div className="text-sm font-semibold text-[var(--text)]">Downstream</div>
            <div className="mt-2 text-sm text-[var(--text-muted)]">
              Downstream nodes are the systems that depend on this node. If the selected node is hot, the issue can spread to the services
              that sit below it.
            </div>
          </div>
          <div className="rounded-2xl border border-[var(--border)] bg-white p-4">
            <div className="text-sm font-semibold text-[var(--text)]">Linked incidents</div>
            <div className="mt-2 text-sm text-[var(--text-muted)]">
              Incidents that appear on a node tell you where real tickets are already clustered. That is usually the best place to click
              next when you want to move from graph theory to active work.
            </div>
          </div>
        </div>
        <div className="mt-4 rounded-2xl border border-[var(--border)] bg-[var(--surface-soft)] p-4 text-sm text-[var(--text-muted)]">
          Practical effect: if one node has many linked incidents and strong downstream impact, it is probably a shared dependency. Start
          there when you want to shrink blast radius and reduce repeated ticket noise.
        </div>
      </ControlSection>

      {summary && (
        <section className="rounded-2xl border bg-white p-5 shadow-sm">
          <div className="grid grid-cols-2 gap-3 md:grid-cols-4">
            <div className="rounded-xl border p-3">
              <div className="text-sm text-gray-500">Nodes</div>
              <div className="mt-1 text-2xl font-bold">{summary.node_count}</div>
            </div>
            <div className="rounded-xl border p-3">
              <div className="text-sm text-gray-500">Edges</div>
              <div className="mt-1 text-2xl font-bold">{summary.edge_count}</div>
            </div>
            <div className="rounded-xl border p-3">
              <div className="text-sm text-gray-500">System Chaos</div>
              <div className="mt-1 text-2xl font-bold">{summary.system_chaos.toFixed(2)}</div>
            </div>
            <div className="rounded-xl border p-3">
              <div className="text-sm text-gray-500">Critical Nodes</div>
              <div className="mt-1 text-2xl font-bold">{summary.critical_nodes.length}</div>
            </div>
          </div>
        </section>
      )}

      {summary && (
        <section className="rounded-2xl border bg-white p-5 shadow-sm">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <h2 className="text-lg font-semibold">Critical Nodes</h2>
              <p className="text-sm text-gray-500">Select a node to inspect upstream, downstream, and linked incidents.</p>
            </div>
          </div>

          <div className="mt-4 grid grid-cols-1 gap-3 md:grid-cols-2 xl:grid-cols-3">
            {summary.critical_nodes.map((node) => (
              <button
                key={node.node}
                type="button"
                onClick={() => void handleSelectNode(node.node)}
                className={`rounded-xl border p-4 text-left transition ${
                  selectedNodeId === node.node ? "border-gray-900 bg-gray-50" : "hover:bg-gray-50"
                }`}
              >
                <div className="flex items-center justify-between gap-3">
                  <div className="font-medium">{node.node}</div>
                  <div className="text-sm text-gray-500">{node.kind}</div>
                </div>
                <div className="mt-2 text-sm text-gray-600">
                  {describeCriticalNode(node.base_chaos, node.effective_chaos, summary.graph[node.node]?.length ?? 0).label}
                </div>
                <div className="mt-2 text-xs text-gray-500">
                  {describeCriticalNode(node.base_chaos, node.effective_chaos, summary.graph[node.node]?.length ?? 0).risk}.{" "}
                  {describeCriticalNode(node.base_chaos, node.effective_chaos, summary.graph[node.node]?.length ?? 0).incidents}
                </div>
                <div className="mt-2 text-xs text-gray-500">
                  Owner: {node.owner_team ?? "unassigned"} · {node.customer_facing ? "customer-facing" : "internal"}
                </div>
                <div className="mt-1 text-xs text-gray-500">{node.blast_radius ?? "No blast radius summary yet."}</div>
                <div className="mt-2 text-xs text-gray-500">
                  {describeCriticalNode(node.base_chaos, node.effective_chaos, summary.graph[node.node]?.length ?? 0).practical}
                </div>
              </button>
            ))}
          </div>
        </section>
      )}

      <TopologyGraph summary={summary} selectedNodeId={selectedNodeId} linkedIncidents={nodeDetail?.related_incidents ?? []} />

      <TopologyDrilldownCard data={nodeDetail} onSelectNode={handleSelectNode} />

      {learningSummary ? <LearningFeedbackCard data={learningSummary} /> : null}

      {summary?.topology_intelligence && (
        <section className="rounded-2xl border bg-white p-5 shadow-sm">
          <h2 className="mb-4 text-lg font-semibold">Topology Intelligence</h2>
          <div className="grid grid-cols-1 gap-4 xl:grid-cols-2">
            <div className="rounded-xl border p-3">
              <div className="text-sm text-gray-500">Learning Source</div>
              <div className="mt-1 text-sm text-gray-700">{summary.topology_intelligence.graph_learning_source}</div>
              <div className="mt-2 text-sm text-gray-600">{summary.topology_intelligence.causal_note}</div>
            </div>
            <div className="rounded-xl border p-3">
              <div className="text-sm text-gray-500">Best Interventions</div>
              <div className="mt-2 space-y-2">
                {summary.topology_intelligence.best_interventions.map((item) => (
                  <div key={item.node} className="rounded-lg border px-3 py-2 text-sm">
                    <div className="font-medium">{item.node}</div>
                    <div className="text-gray-600">
                      score {item.intervention_score.toFixed(2)} · gain {item.learned_gain.toFixed(2)} · obs{" "}
                      {item.observations}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>

          <div className="mt-4 grid grid-cols-1 gap-4 xl:grid-cols-2">
            <div className="rounded-xl border p-3">
              <div className="text-sm text-gray-500">Hidden Dependencies</div>
              <div className="mt-2 space-y-2">
                {summary.topology_intelligence.hidden_dependencies.slice(0, 5).map((edge) => (
                  <div key={`${edge.source}->${edge.target}`} className="rounded-lg border px-3 py-2 text-sm">
                    <div className="font-medium">
                      {edge.source} → {edge.target}
                    </div>
                    <div className="text-gray-600">
                      weight {edge.weight.toFixed(2)} · shared incidents {edge.shared_incidents}
                    </div>
                  </div>
                ))}
              </div>
            </div>

            <div className="rounded-xl border p-3">
              <div className="text-sm text-gray-500">Counterfactual Estimates</div>
              <div className="mt-2 space-y-2">
                {summary.topology_intelligence.counterfactuals.slice(0, 5).map((item) => (
                  <div key={item.node} className="rounded-lg border px-3 py-2 text-sm">
                    <div className="font-medium">{item.node}</div>
                    <div className="text-gray-600">
                      {item.recommended_action} · chaos {item.system_chaos_before.toFixed(2)} →{" "}
                      {item.system_chaos_after.toFixed(2)} · confidence {Math.round(item.confidence * 100)}%
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </section>
      )}
    </div>
  );
}
