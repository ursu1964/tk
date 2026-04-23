import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";
import ActionCenterPage from "../ActionCenterPage";

const getAutonomyDashboardMock = vi.hoisted(() => vi.fn());
const getAutonomyHistoryMock = vi.hoisted(() => vi.fn());
const getAgentDashboardMock = vi.hoisted(() => vi.fn());
const runAnalysisMock = vi.hoisted(() => vi.fn());

vi.mock("../../hooks/useRuntimeEvents", () => ({
  useRuntimeEvents: vi.fn(),
  isAutonomyRuntimeEvent: () => false,
}));

vi.mock("../../api/reports", () => ({
  getAutonomyDashboard: getAutonomyDashboardMock,
  getAutonomyHistory: getAutonomyHistoryMock,
  getAgentDashboard: getAgentDashboardMock,
  runAnalysis: runAnalysisMock,
  runAlertFlow: vi.fn(),
  executeAgentAction: vi.fn(),
  requestAgentRollback: vi.fn(),
  approveAutonomyAction: vi.fn(),
  rejectAutonomyAction: vi.fn(),
}));

describe("ActionCenterPage", () => {
  it("hydrates query-driven selection and forwards analysis requests", async () => {
    getAutonomyDashboardMock.mockResolvedValue({
      context: {
        environment: "prod",
        zone: "STABLE",
        pressure: 0.4,
        chaos_score: 0.2,
        instability: 0.1,
        total_open_incidents: 2,
        total_sla_breaches: 1,
        worker_enabled: true,
        provider_ok: true,
        ready: true,
        signals: ["sig-a"],
        summary: "summary",
        runbook_hint: "hint",
      },
      decisions: [
        {
          action: "deploy_fix",
          label: "Deploy Fix",
          type: "action",
          risk: "low",
          rollback_capable: true,
          status: "approved",
          rank: 1,
          score: 0.88,
          policy_result: true,
          reason: "safe",
        },
      ],
      pending_approvals: [],
      summary: ["ok"],
      executed: [],
      blocked: [],
    });
    getAutonomyHistoryMock.mockResolvedValue({ approvals: [], events: [] });
    getAgentDashboardMock.mockResolvedValue({
      agents: [],
      active_agent_count: 3,
      total_agent_count: 3,
      heartbeats: [],
      analysis_links: [],
      messages: [],
      memory: [],
      pending_approvals: [],
    });
    runAnalysisMock.mockResolvedValue({
      analysis_id: "analysis-1",
      dashboard: {
        context: {
          environment: "prod",
          zone: "STABLE",
          pressure: 0.4,
          chaos_score: 0.2,
          instability: 0.1,
          total_open_incidents: 2,
          total_sla_breaches: 1,
          worker_enabled: true,
          provider_ok: true,
          ready: true,
          signals: ["sig-a"],
          summary: "summary",
          runbook_hint: "hint",
        },
        decisions: [
          {
            action: "deploy_fix",
            label: "Deploy Fix",
            type: "action",
            risk: "low",
            rollback_capable: true,
            status: "approved",
            rank: 1,
            score: 0.88,
            policy_result: true,
            reason: "safe",
          },
        ],
        pending_approvals: [],
        summary: ["ok"],
        executed: [],
        blocked: [],
      },
      selected_action: "deploy_fix",
      trace: {},
    });

    render(
      <MemoryRouter
        initialEntries={["/action-center?incidentId=INC-100&action=deploy_fix"]}
        future={{ v7_startTransition: true, v7_relativeSplatPath: true }}
      >
        <Routes>
          <Route path="/action-center" element={<ActionCenterPage />} />
        </Routes>
      </MemoryRouter>,
    );

    await waitFor(() => {
      expect(screen.getByText("Selected action:")).toBeInTheDocument();
    });
    expect(screen.getAllByText("deploy_fix").length).toBeGreaterThan(0);
    expect(screen.getByText("Live updates: waiting for /runtime/events/ws")).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: "Run Analysis" }));

    await waitFor(() => {
      expect(runAnalysisMock).toHaveBeenCalled();
    });
    expect(runAnalysisMock.mock.calls[0][0]).toMatchObject({
      incident_id: "INC-100",
      text: expect.stringContaining("Webhook alert received"),
    });
  });
});
