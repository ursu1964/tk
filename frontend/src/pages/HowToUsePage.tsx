import { Link } from "react-router-dom";
import { ControlPageFrame } from "../components/control";
import WorkflowGuide from "../components/shared/WorkflowGuide";

const recommendedPath = [
  {
    step: "1",
    title: "Open Incidents",
    detail: "Start with the full incident list so you can see the ticket number and pick the item you want to analyze.",
    to: "/incidents",
    ribbon: "Start here",
    nextStep: "Then open Incident Analysis and choose the same ticket.",
  },
  {
    step: "2",
    title: "Open Incident Analysis",
    detail: "Move the same ticket into the analysis queue and read the related servers, applications, and events.",
    to: "/incident-analysis",
    nextStep: "Then ask a question or send the ticket to Action Center.",
  },
  {
    step: "3",
    title: "Decide the next action",
    detail: "Use Advisory, Forecasting, or Action Center to see the safest response before you approve anything.",
    to: "/advisory",
    nextStep: "Then run Forecasting or approve the recommended action.",
  },
] as const;

type RecommendedPathItem = {
  step: string;
  title: string;
  detail: string;
  to: string;
  ribbon?: string;
  nextStep?: string;
};

const recommendedPathCards = recommendedPath as readonly RecommendedPathItem[];

const quickStarts = [
  {
    eyebrow: "Ticket hunting",
    title: "Find a ticket and inspect it",
    detail: "Best when you want to browse the backlog, pick a ticket number, and understand the evidence behind it.",
    to: "/incidents",
    action: "Open Incidents",
  },
  {
    eyebrow: "Ticket analysis",
    title: "Ask questions about one incident",
    detail: "Best when you already know the ticket and want a natural-language answer, related evidence, and next steps.",
    to: "/incident-analysis",
    action: "Open Incident Analysis",
  },
  {
    eyebrow: "System health",
    title: "See what is affecting stability",
    detail: "Best when you want the health picture first and then jump into the tickets behind it.",
    to: "/stability",
    action: "Open System Stability",
  },
  {
    eyebrow: "Decision support",
    title: "Test a response before acting",
    detail: "Best when you want to simulate the impact of a fix or compare the advisory recommendation.",
    to: "/forecasting",
    action: "Open Forecasting",
  },
  {
    eyebrow: "Automation view",
    title: "Watch the agents",
    detail: "Best when you want to understand what the automation layer is doing and what it decided.",
    to: "/reporting",
    action: "Open Reports",
  },
  {
    eyebrow: "History and lineage",
    title: "Trace events end to end",
    detail: "Best when you need to inspect event flow, replay, or audit what happened across the system.",
    to: "/audit-replay",
    action: "Open Audit & Replay",
  },
] as const;

export default function HowToUsePage() {
  return (
    <ControlPageFrame
      title="How to Use the Platform"
      subtitle="A start-to-finish walkthrough for tickets, agents, forecasting, and reporting."
      stateLabel="Guide"
      stateTone="stable"
      kpis={[
        { label: "Start here", value: "Platform guide" },
        { label: "Primary flow", value: "Incident → Action" },
        { label: "Analysis", value: "Forecasting + Advisory" },
        { label: "Operations", value: "Reports + Agents" },
      ]}
    >
      <section className="control-section control-panel onboarding-hero">
        <div className="control-section__header">
          <div>
            <h2 className="control-section__title">Recommended first path</h2>
            <p className="control-section__subtitle">
              If you are new, follow this path first. It shows you how to find one ticket, inspect it, and decide what to do next.
            </p>
          </div>
          <div className="onboarding-hero__aside">
            <div className="onboarding-hero__label">Fast start</div>
            <div className="onboarding-hero__value">3 clicks</div>
          </div>
        </div>

        <div className="onboarding-path">
          {recommendedPathCards.map((item) => (
            <article key={item.step} className={`onboarding-path__card ${item.step === "1" ? "onboarding-path__card--start" : ""}`}>
              <div className="onboarding-path__step">{item.step}</div>
              <div className="onboarding-path__body">
                {item.ribbon ? <div className="onboarding-path__ribbon">{item.ribbon}</div> : null}
                <div className="onboarding-path__title">{item.title}</div>
                <div className="onboarding-path__detail">{item.detail}</div>
                <div className="button-row onboarding-path__actions">
                  <Link to={item.to} className="button-primary">
                    Open now
                  </Link>
                </div>
                {item.nextStep ? <div className="onboarding-path__next">{item.nextStep}</div> : null}
              </div>
            </article>
          ))}
        </div>

        <div className="onboarding-hero__note">
          This is the safest flow for a new user: find the ticket, inspect the evidence, then choose whether to analyze, forecast, or remediate.
        </div>
      </section>

      <section className="control-section control-panel">
        <div className="control-section__header">
          <div>
            <h2 className="control-section__title">Open the graph view</h2>
            <p className="control-section__subtitle">
              Use this when you want to see the service graph, dependency heatmap, and root-cause preview in one place.
            </p>
          </div>
        </div>
        <div className="graph-cta">
          <div className="graph-cta__body">
            <div className="graph-cta__eyebrow">Graph View</div>
            <div className="graph-cta__title">Topology nodes, edges, and propagation paths</div>
            <div className="graph-cta__detail">
              The graph shows how one node affects another, where pressure is concentrated, and which services are likely driving the incident.
            </div>
            <div className="graph-cta__detail">
              Practical effect: when you know the graph, you can choose the safest ticket, the safest next action, and the best place to start remediation.
            </div>
          </div>
          <div className="graph-cta__actions">
            <Link to="/analysis-builder" className="button-primary">
              Open Graph View
            </Link>
            <Link to="/topology" className="button-secondary">
              Open Topology
            </Link>
          </div>
        </div>
      </section>

      <section className="control-section control-panel">
        <div className="control-section__header">
          <div>
            <h2 className="control-section__title">Choose your starting point</h2>
            <p className="control-section__subtitle">
              Click the card that matches what you want to do. Each card opens the page that best fits that task.
            </p>
          </div>
        </div>

        <div className="onboarding-grid">
          {quickStarts.map((item) => (
            <article key={item.to} className="onboarding-card">
              <div className="onboarding-card__eyebrow">{item.eyebrow}</div>
              <div className="onboarding-card__title">{item.title}</div>
              <div className="onboarding-card__detail">{item.detail}</div>
              <div className="button-row onboarding-card__actions">
                <Link to={item.to} className="button-primary">
                  {item.action}
                </Link>
                <Link to={item.to} className="button-secondary">
                  Open page
                </Link>
              </div>
            </article>
          ))}
        </div>
      </section>

      <WorkflowGuide
        title="1. Start with a ticket"
        intro="Use this when you want to inspect one incident from the live database."
        steps={[
          { title: "Open Incidents", detail: "Go to the full incident list and pick a ticket number you want to work on." },
          { title: "Open Incident Analysis", detail: "Select the same ticket in the ticket queue so the page can load its evidence." },
          { title: "Read the evidence", detail: "Check related servers, applications, events, SLA status, and correlation confidence." },
        ]}
        links={[
          { label: "Open Incidents", to: "/incidents" },
          { label: "Open Incident Analysis", to: "/incident-analysis" },
        ]}
        footer="This is the safest way to start when you already have a specific ticket or you want to browse the full backlog."
      />

      <WorkflowGuide
        title="2. Decide what to do"
        intro="Use this when you know the ticket and want a next action."
        steps={[
          { title: "Ask in natural language", detail: "Write a question like 'What is the safest next action?' and read the operator summary." },
          { title: "Send to Action Center", detail: "Move the ticket into the approval and execution flow if remediation is needed." },
          { title: "Open Forecasting", detail: "Run a scenario to see how the incident may evolve if you take or delay action." },
        ]}
        links={[
          { label: "Open Action Center", to: "/action-center" },
          { label: "Open Forecasting", to: "/forecasting" },
          { label: "Open Advisory", to: "/advisory" },
        ]}
        footer="Incident Analysis is for investigation. Action Center is for approval and execution. Forecasting is for testing what might happen next."
      />

      <WorkflowGuide
        title="3. Watch the agents"
        intro="Use this when you want to see what the automation layer is doing."
        steps={[
          { title: "Open Reports", detail: "Use the Multi-Agent Coordination section to see agents, heartbeats, and memory." },
          { title: "Trigger or ping agents", detail: "Refresh their status and watch the coordination state change." },
          { title: "Check the event trail", detail: "Use Command Center and Audit & Replay to see the operational trace behind the actions." },
        ]}
        links={[
          { label: "Open Reports", to: "/reporting" },
          { label: "Open Command Center", to: "/" },
          { label: "Open Audit & Replay", to: "/audit-replay" },
        ]}
        footer="Reports shows the agents themselves. Action Center shows decisions and execution. Command Center shows the system-wide context."
      />

      <WorkflowGuide
        title="4. Check system health"
        intro="Use this when you want to understand overall stability or find likely database-related incidents."
        steps={[
          { title: "Open System Stability", detail: "Review entropy, volatility, instability, and the stability trend." },
          { title: "Jump to a ticket", detail: "Use the Database Tickets section to open a ticket straight in analysis." },
          { title: "Compare with events", detail: "Check the event stream and replay pages when you want lineage and history." },
        ]}
        links={[
          { label: "Open System Stability", to: "/stability" },
          { label: "Open Events", to: "/events" },
          { label: "Open Replay", to: "/audit-replay" },
        ]}
        footer="This is the best path when you are trying to connect system-wide signals back to the tickets behind them."
      />
    </ControlPageFrame>
  );
}
