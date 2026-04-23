import { NavLink } from "react-router-dom";
const operationalLinks = [
  { to: "/", label: "Command Center", meta: "Overview" },
  { to: "/guide", label: "How to Use", meta: "Guide" },
  { to: "/incident-analysis", label: "Incident Analysis", meta: "Triage" },
  { to: "/action-center", label: "Action Center", meta: "Remediate" },
  { to: "/advisory", label: "Advisory", meta: "Recommend" },
  { to: "/stability", label: "System Stability", meta: "Health" },
];

const analysisLinks = [
  { to: "/analysis-builder", label: "Graph View", meta: "Graphs" },
  { to: "/forecasting", label: "Forecasting", meta: "Projection" },
  { to: "/forecast/backtest", label: "Forecast Backtest", meta: "Validation" },
  { to: "/topology", label: "Topology", meta: "Dependencies" },
  { to: "/correlations", label: "Correlations", meta: "Signals" },
  { to: "/experiments/compare", label: "Experiment Compare", meta: "Compare" },
  { to: "/rl-training", label: "RL Training", meta: "Learning" },
];

const lifecycleLinks = [
  { to: "/workflow", label: "Operator Workflow", meta: "Playbook" },
  { to: "/training", label: "Training Playbook", meta: "Enablement" },
  { to: "/certification", label: "Certification", meta: "Readiness" },
  { to: "/go-live", label: "Go-Live Gate", meta: "Approval" },
  { to: "/post-go-live", label: "Post-Go-Live Plan", meta: "Stabilize" },
  { to: "/roadmap", label: "Evolution Roadmap", meta: "Future" },
];

const reportingLinks = [
  { to: "/servers", label: "Servers", meta: "Inventory" },
  { to: "/applications", label: "Applications", meta: "Estate" },
  { to: "/rollout-monitor", label: "Rollout Monitor", meta: "Delivery" },
  { to: "/tenants", label: "Tenant Console", meta: "Multi-tenant" },
  { to: "/reporting", label: "Reporting", meta: "Outputs" },
  { to: "/events", label: "Events", meta: "Stream" },
  { to: "/reports/preview", label: "Report Preview", meta: "Draft" },
  { to: "/reports/history", label: "Report History", meta: "Archive" },
  { to: "/audit-replay", label: "Audit & Replay", meta: "Trace" },
  { to: "/simulation", label: "Simulation", meta: "Shadow" },
  { to: "/statistics", label: "Statistics", meta: "Metrics" },
];

export default function Sidebar() {
  return (
    <aside className="app-sidebar no-print">
      <div className="sidebar-brand">
        <div className="sidebar-brand__eyebrow">Incident Intelligence Platform</div>
        <div className="sidebar-brand__title">Ticket Analytics</div>
        <div className="sidebar-brand__subtitle">Design-led operations for entropy, propagation, and remediation.</div>
      </div>

      <nav className="sidebar-nav">
        <section className="sidebar-section">
          <div className="sidebar-section__title">Operational Control</div>
          {operationalLinks.map((link) => (
            <NavLink
              key={link.to}
              to={link.to}
              className={({ isActive }) => `sidebar-link ${isActive ? "sidebar-link--active" : ""}`.trim()}
            >
              <span className="sidebar-link__label">{link.label}</span>
              <span className="sidebar-link__meta">{link.meta}</span>
            </NavLink>
          ))}
        </section>

        <section className="sidebar-section">
          <div className="sidebar-section__title">Analysis & Prediction</div>
          {analysisLinks.map((link) => (
            <NavLink
              key={link.to}
              to={link.to}
              className={({ isActive }) => `sidebar-link ${isActive ? "sidebar-link--active" : ""}`.trim()}
            >
              <span className="sidebar-link__label">{link.label}</span>
              <span className="sidebar-link__meta">{link.meta}</span>
            </NavLink>
          ))}
        </section>

        <section className="sidebar-section">
          <div className="sidebar-section__title">Lifecycle & Reporting</div>
          {lifecycleLinks.map((link) => (
            <NavLink
              key={link.to}
              to={link.to}
              className={({ isActive }) => `sidebar-link ${isActive ? "sidebar-link--active" : ""}`.trim()}
            >
              <span className="sidebar-link__label">{link.label}</span>
              <span className="sidebar-link__meta">{link.meta}</span>
            </NavLink>
          ))}
        </section>

        <details className="sidebar-foldout">
          <summary className="sidebar-foldout__summary">More views</summary>
          <div className="sidebar-nav" style={{ marginTop: "0.5rem" }}>
            {reportingLinks.map((link) => (
              <NavLink
                key={link.to}
                to={link.to}
                className={({ isActive }) => `sidebar-link ${isActive ? "sidebar-link--active" : ""}`.trim()}
              >
                <span className="sidebar-link__label">{link.label}</span>
                <span className="sidebar-link__meta">{link.meta}</span>
              </NavLink>
            ))}
          </div>
        </details>
      </nav>
    </aside>
  );
}
