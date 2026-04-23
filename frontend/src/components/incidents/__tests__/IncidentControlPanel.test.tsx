import { render, screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import IncidentControlPanel from "../IncidentControlPanel";

const getControlStatusMock = vi.hoisted(() => vi.fn());
const executeControlActionMock = vi.hoisted(() => vi.fn());

vi.mock("../../../hooks/useRuntimeEvents", () => ({
  useRuntimeEvents: vi.fn(),
  isAutonomyRuntimeEvent: () => false,
}));

vi.mock("../../../api/control", () => ({
  getControlStatus: getControlStatusMock,
  executeControlAction: executeControlActionMock,
}));

describe("IncidentControlPanel", () => {
  it("renders the live control state after the initial fetch", async () => {
    getControlStatusMock.mockResolvedValue({
      incident_id: "inc-1",
      latest: {
        id: "record-1",
        tenant_id: "tenant-a",
        incident_id: "inc-1",
        action: "restart_service",
        mode: "controlled",
        canary_passed: true,
        rollback_triggered: false,
        status: "executed",
        reward: 1.25,
        decision: {},
        verification: {},
        result: {},
        created_at: "2026-04-22T00:00:00Z",
      },
      history: [],
    });

    render(<IncidentControlPanel incidentId="inc-1" decision={null} />);

    await waitFor(() => {
      expect(screen.getByText("restart_service")).toBeInTheDocument();
    });
    expect(screen.getByText("passed")).toBeInTheDocument();
    expect(screen.getByText("not triggered")).toBeInTheDocument();
  });
});
