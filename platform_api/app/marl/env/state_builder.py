from __future__ import annotations

from datetime import datetime, timezone
from typing import Any


def build_state(
    *,
    observability: dict | None = None,
    topology: dict | None = None,
    summary: dict | None = None,
    ticket_rows: list[dict[str, Any]] | None = None,
    service_metrics: list[dict[str, Any]] | None = None,
    topology_nodes: list[dict[str, Any]] | None = None,
    global_signals: dict | None = None,
) -> dict:
    summary = summary or {}
    observability = observability or {}
    topology = topology or {}
    ticket_rows = ticket_rows or []
    service_metrics = service_metrics or []
    topology_nodes = topology_nodes or []
    global_signals = global_signals or {}

    if topology_nodes:
        nodes = _build_nodes_from_rows(
            ticket_rows=ticket_rows,
            service_metrics=service_metrics,
            topology_nodes=topology_nodes,
            global_signals=global_signals,
            observability=observability,
            topology=topology,
        )
    else:
        nodes = _build_nodes_from_topology(observability=observability, topology=topology)

    global_state = {
        "ticket_count": int(
            global_signals.get("ticket_count", summary.get("ticket_count", len(ticket_rows)))
        ),
        "active_incidents": int(
            global_signals.get("active_incidents", summary.get("active_incidents", 0))
        ),
        "entropy": float(global_signals.get("entropy", observability.get("entropy", 0.0))),
        "chaos_score": float(
            global_signals.get("chaos_score", observability.get("chaos", topology.get("system_chaos", 0.0)))
        ),
        "forecast_pressure": float(
            global_signals.get("forecast_pressure", observability.get("latest_pressure", 0.0))
        ),
        "business_risk": float(global_signals.get("business_risk", summary.get("business_risk", observability.get("chaos", 0.0)))),
        "pending_approvals": int(global_signals.get("pending_approvals", summary.get("pending_approvals", 0))),
        "advisory_backlog": int(global_signals.get("advisory_backlog", summary.get("advisory_backlog", 0))),
    }

    return {
        "window_start": summary.get("window_start", datetime.now(timezone.utc).isoformat()),
        "window_end": summary.get("window_end", datetime.now(timezone.utc).isoformat()),
        "global": global_state,
        "nodes": nodes,
    }


def _build_nodes_from_rows(
    *,
    ticket_rows: list[dict[str, Any]],
    service_metrics: list[dict[str, Any]],
    topology_nodes: list[dict[str, Any]],
    global_signals: dict,
    observability: dict,
    topology: dict,
) -> dict[str, dict]:
    node_map: dict[str, dict] = {}
    metrics_by_node = {str(item.get("node_id")): item for item in service_metrics if item.get("node_id")}
    tickets_by_node: dict[str, list[dict[str, Any]]] = {}

    for ticket in ticket_rows:
        node_id = ticket.get("service_id") or ticket.get("application_id") or ticket.get("server_id")
        if not node_id:
            continue
        tickets_by_node.setdefault(str(node_id), []).append(ticket)

    for node in topology_nodes:
        node_id = str(node.get("node_id") or node.get("id") or node.get("name") or "")
        if not node_id:
            continue
        node_tickets = tickets_by_node.get(node_id, [])
        metric = metrics_by_node.get(node_id, {})
        severity_values = [float(row.get("severity_score", 0.0)) for row in node_tickets]
        severity_index = sum(severity_values) / len(severity_values) if severity_values else 0.0
        effective_chaos = float(metric.get("chaos_score", node.get("chaos_score", 0.0)))
        node_map[node_id] = {
            "node_id": node_id,
            "node_type": node.get("node_type", "service"),
            "ticket_count": len(node_tickets),
            "severity_index": round(severity_index, 4),
            "entropy": float(metric.get("entropy", observability.get("entropy", 0.0))),
            "chaos_score": effective_chaos,
            "regime": metric.get("regime", "unstable" if effective_chaos >= 0.75 else "stable"),
            "centrality": float(metric.get("centrality", topology.get("node_centrality", {}).get(node_id, 0.0))),
            "business_impact": float(metric.get("business_impact", effective_chaos)),
        }

    return node_map


def _build_nodes_from_topology(*, observability: dict, topology: dict) -> dict[str, dict]:
    nodes: dict[str, dict] = {}
    critical_nodes = topology.get("critical_nodes", []) if isinstance(topology, dict) else []
    node_centrality = topology.get("node_centrality", {}) if isinstance(topology, dict) else {}

    for item in critical_nodes:
        node = item.get("node")
        if not node:
            continue
        effective_chaos = float(item.get("effective_chaos", 0.0))
        nodes[node] = {
            "ticket_count": int(item.get("observations", 0)),
            "severity_index": effective_chaos,
            "entropy": float(observability.get("entropy", 0.0)),
            "chaos_score": effective_chaos,
            "regime": "unstable" if effective_chaos >= 0.75 else "stable",
            "centrality": float(node_centrality.get(node, 0.0)),
            "business_impact": effective_chaos,
        }

    return nodes
